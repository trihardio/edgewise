"""Calibration from Deribit prints (hour after Friday 08:00 UTC, 2024-11-22 .. 2026-12-11). PREREG deviation D1.
Per print: mark IV (vega-adjusted trade IV), parity forward per expiry, |delta|. Per coin-Friday: OTM mark-IV smile
per expiry at the delta grid, k = IV / DVOL(08:00) on the tenor grid. Pooled k (and by regime), effective
half-spreads, parity basis vs funding basis. Also writes the per-instrument smiles engine P prices from. No P&L.

Run: .venv/bin/python -I scripts/research/round14/w3_options/calib2.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

from calib import DBUCKETS, DGRID, TBUCKETS, TGRID, series  # noqa: E402
from common import CACHE, HERE, OUT, delta  # noqa: E402

MON = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}


def parse(name: str):
    _, d, k, t = name.split("-")
    exp = pd.Timestamp(year=2000 + int(d[-2:]), month=MON[d[-5:-2]], day=int(d[:-5]), hour=8, tz="UTC")
    return exp, float(k), t == "C"


def funding_basis(coin: str) -> pd.Series:
    """Trailing 7-day mean of perpetual funding, annualised; value at t uses stamps up to t."""
    f = pd.read_csv(CACHE / f"funding_{coin}.csv", index_col=0, parse_dates=True).iloc[:, 0]
    return (f.rolling("7D").mean() * 3 * 365).rename("basis")


def instruments(df: pd.DataFrame, t0: pd.Timestamp) -> pd.DataFrame:
    p = df.instrument_name.map(parse)
    df = df.assign(exp=[x[0] for x in p], K=[x[1] for x in p], call=[x[2] for x in p])
    ts = pd.to_datetime(df.timestamp, unit="ms", utc=True)
    df["T"] = (df.exp - ts).dt.total_seconds() / 86400
    df = df[(df["T"] > 0.5) & (df.mark_price > 0) & (df.iv > 0) & (df.price > 0)].copy()
    t = df["T"] / 365
    s = df.iv / 100
    d1 = (np.log(df.index_price / df.K) + 0.5 * s**2 * t) / (s * np.sqrt(t))
    veg = norm.pdf(d1) * np.sqrt(t)  # d(coin price)/d(vol)
    adj = np.clip((df.mark_price - df.price) / veg.where(veg > 1e-3), -0.10, 0.10)
    df["mark_iv"] = 100 * (s + adj)
    df["hs"] = (df.price - df.mark_price).abs() / df.mark_price
    df = df.dropna(subset=["mark_iv"])
    g = df.groupby("instrument_name").agg(exp=("exp", "first"), K=("K", "first"), call=("call", "first"),
                                          T=("T", "median"), mark=("mark_price", "median"), mark_iv=("mark_iv", "median"),
                                          idx=("index_price", "median"), n=("price", "size")).reset_index()
    g["T"] = (g.exp - t0 - pd.Timedelta(minutes=30)).dt.total_seconds() / 86400  # tenor at mid-hour
    return g, df


def parity_forward(g: pd.DataFrame) -> pd.Series:
    """F / index per expiry from same-strike call and put marks (coin units: c - p = 1 - K/F)."""
    out = {}
    for exp, e in g.groupby("exp"):
        c = e[e.call].set_index("K")
        p = e[~e.call].set_index("K")
        both = c.index.intersection(p.index)
        r = []
        for k in both:
            den = 1 - (c.loc[k, "mark"] - p.loc[k, "mark"])
            idx = (c.loc[k, "idx"] + p.loc[k, "idx"]) / 2
            if den > 0 and abs(np.log(k / idx)) < 0.15:
                r.append(k / den / idx)
        if r:
            out[exp] = float(np.median(r))
    return pd.Series(out, dtype=float)


if __name__ == "__main__":
    S = series()
    reg = pd.read_csv(HERE.parent / "regimes_crypto.csv", index_col=0, parse_dates=True)["regime"]
    fb = {c: funding_basis(c) for c in ("BTC", "ETH")}
    krows, hsrows, brows, smiles = [], [], [], []
    for path in sorted((CACHE / "prints").glob("*.csv")):
        coin, day = path.stem.split("_")
        t0 = pd.Timestamp(day, tz="UTC") + pd.Timedelta(hours=8)
        raw = pd.read_csv(path)
        if not len(raw):
            continue
        g, prints = instruments(raw, t0)
        fr = parity_forward(g)
        fund_b = float(fb[coin][fb[coin].index <= t0].iloc[-1])
        bexp = {e: np.log(r) / (float(g[g.exp == e]["T"].iloc[0]) / 365) for e, r in fr.items()
                if float(g[g.exp == e]["T"].iloc[0]) >= 3}
        bday = float(np.median(list(bexp.values()))) if bexp else fund_b
        for e, b in bexp.items():
            brows.append({"day": day, "coin": coin, "exp": e, "T": float(g[g.exp == e]["T"].iloc[0]), "parity_basis": b,
                          "funding_basis": fund_b})
        g["F"] = [row.idx * (fr[row.exp] if row.exp in fr.index else np.exp(bday * row.T / 365)) for row in g.itertuples()]
        g["delta"] = delta(g.F, g.K, g["T"] / 365, g.mark_iv / 100, g.call.values)
        g["otm"] = np.where(g.call, g.K >= g.F, g.K < g.F)
        g.insert(0, "coin", coin)
        g.insert(0, "day", day)
        smiles.append(g)
        dv = float(S[coin]["dvol"].get(t0, np.nan))
        lab = reg.get(t0.normalize() - pd.Timedelta(days=1), "none")
        rows = []
        for (exp, call), e in g[g.otm].groupby(["exp", "call"]):
            e = e.assign(ad=e.delta.abs()).sort_values("ad")
            e = e[(e.ad > 0.005) & (e.ad < 0.55)]
            if len(e) < 3:
                continue
            iv = np.interp(DGRID, e.ad.values, e.mark_iv.values)
            rows += [{"T": float(e["T"].iloc[0]), "side": "call" if call else "put", "d": d, "iv": x,
                      "covered": bool(e.ad.min() <= d <= e.ad.max())} for d, x in zip(DGRID, iv)]
        r = pd.DataFrame(rows)
        if len(r) and np.isfinite(dv):
            for (side, d), q in r.groupby(["side", "d"]):
                q = q.sort_values("T")
                iv = np.interp(TGRID, q["T"].values, q["iv"].values)
                krows += [{"day": day, "coin": coin, "regime": lab, "side": side, "d": d, "T": tt, "k": x / dv,
                           "covered_share": float(q.covered.mean())} for tt, x in zip(TGRID, iv)]
        po = prints.merge(g[["instrument_name", "delta", "otm"]], on="instrument_name")
        po = po[po.otm].assign(ad=lambda x: x.delta.abs())
        po["db"] = pd.cut(po.ad, DBUCKETS, right=False, labels=False)
        po["tb"] = pd.cut(po["T"], TBUCKETS, right=False, labels=False)
        for (db, tb), q in po.dropna(subset=["db", "tb"]).groupby(["db", "tb"]):
            hsrows.append({"day": day, "coin": coin, "db": int(db), "tb": int(tb), "hs": float(q.hs.median()), "n": len(q)})
    K = pd.DataFrame(krows)
    K.to_csv(OUT / "p_k_per_friday.csv", index=False)
    H = pd.DataFrame(hsrows)
    H.to_csv(OUT / "p_hs_per_friday.csv", index=False)
    pd.DataFrame(brows).to_csv(OUT / "p_basis.csv", index=False)
    pd.concat(smiles).to_csv(OUT / "p_smiles.csv.gz", index=False)
    K.groupby(["coin", "side", "d", "T"]).k.median().rename("k").reset_index().to_csv(OUT / "calib_k_pooled.csv", index=False)
    K.groupby(["coin", "regime", "side", "d", "T"]).k.median().rename("k").reset_index().to_csv(OUT / "calib_k_regime.csv", index=False)
    H.assign(w=H.hs * H.n).groupby(["coin", "db", "tb"]).apply(
        lambda q: pd.Series({"hs": float(np.median(np.repeat(q.hs.values, q.n.values))), "n": int(q.n.sum())}),
        include_groups=False).reset_index().to_csv(OUT / "calib_hs_pooled.csv", index=False)
    print("coin-Fridays", K.groupby(["coin", "day"]).ngroups, "k rows", len(K), "hs rows", len(H), "basis rows", len(brows))
