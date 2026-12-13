"""Round 14.5 C, tasks 1 and 2a: plateau around V36 (11 versions P00-P10) and the combo-fee version E1.
Reuses the round 14 W3 engines unchanged (sim.trade_m, enginep.trade_p) and its caches; writes only to ./out.
Run: ../../../../.venv/bin/python -I run_plateau.py
"""

from __future__ import annotations

import sys
from pathlib import Path

W3 = Path(__file__).resolve().parents[2] / "round14" / "w3_options"
HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(W3))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import enginep  # noqa: E402
import run  # noqa: E402  (SPLIT, LAST, boot_p5)
import sim  # noqa: E402

VERS = {  # id: (short, wing, cut)
    "P00": (0.30, 0.10, 0.50), "P01": (0.25, 0.05, 0.50), "P02": (0.25, 0.10, 0.50), "P03": (0.25, 0.15, 0.50),
    "P04": (0.30, 0.05, 0.50), "P05": (0.30, 0.15, 0.50), "P06": (0.35, 0.05, 0.50), "P07": (0.35, 0.10, 0.50),
    "P08": (0.35, 0.15, 0.50), "P09": (0.30, 0.10, 0.45), "P10": (0.30, 0.10, 0.55),
}
VAR = {"base": (1.0, 1.0, False), "x2": (2.0, 2.0, False), "combo": (1.0, 1.0, True), "combo_x2": (2.0, 2.0, True)}


def friday_features() -> pd.DataFrame:
    feats = pd.read_csv(W3 / "out" / "features_m.csv", parse_dates=["t"])
    fr = feats[feats.t.dt.day_of_week == 4].copy()
    dvh = {c: sim.S[c]["dvol"] for c in run.COINS}
    q = []
    for r in fr.itertuples():  # same definition as round 14 sens.py: share of trailing 08:00 values strictly below
        h = dvh[r.coin]
        h = h[(h.index.hour == 8) & (h.index < r.t) & (h.index >= r.t - pd.Timedelta(days=365))]
        q.append(float((h < r.dvol).mean()) if len(h) >= 90 else np.nan)
    fr["pct"] = q
    return fr[fr.regime.isin(["bull", "bear", "mixed"])]


def combo_fee(spot, price, fee_mult):
    """Deribit option combo discount applied to engine P's 4 legs, ordered short put, wing put, short call, wing call:
    sum sold-leg fees and bought-leg fees, the lower direction pays zero (per-leg 12.5% cap applied first)."""
    f = np.asarray(sim.fee(spot, price, fee_mult), dtype=float)
    assert f.shape == (4,)
    sold, bought = [0, 2], [1, 3]
    out = np.zeros_like(f)
    keep = sold if f[sold].sum() >= f[bought].sum() else bought
    out[keep] = f[keep]
    return out


def stats(t: pd.DataFrame) -> dict:
    if not len(t):
        return {"n": 0}
    r = t.R
    w, l = r[r > 0], r[r <= 0]
    be = 100 * (-l.mean()) / (w.mean() - l.mean()) if len(w) and len(l) else np.nan
    pf = w.sum() / -l.sum() if len(l) and l.sum() < 0 else np.nan
    return {"n": len(t), "win": round(100 * (r > 0).mean(), 1), "be": round(be, 1), "meanR": round(r.mean(), 4),
            "PF": round(pf, 2), "BTC": round(t[t.coin == "BTC"].R.mean(), 4) if (t.coin == "BTC").any() else np.nan,
            "ETH": round(t[t.coin == "ETH"].R.mean(), 4) if (t.coin == "ETH").any() else np.nan}


def main() -> None:
    fr = friday_features()
    fr = fr[fr.pct >= 0.45 - 1e-9]  # covers every cut used (45, 50, 55)
    rows = []
    for (ds, dw) in sorted({(v[0], v[1]) for v in VERS.values()}):
        for r in fr.itertuples():
            for vn, (fm, hm, cb) in VAR.items():
                x = sim.trade_m(r.coin, r.t, "IC", ds, dw, 7, "hold", fee_mult=fm, hs_mult=hm, combo=cb)
                if x and x["exit"] <= run.LAST:
                    rows.append({**x, "ds": ds, "dw": dw, "var": vn, "pct": r.pct, "pct_ok": r.pct_ok, "regime": r.regime})
    m = pd.DataFrame(rows)
    m.to_csv(OUT / "plateau_m_trades.csv.gz", index=False)

    # Engine P: Fridays with cached prints, same feature rows
    days = sorted({p.stem.split("_")[1] for p in (W3 / "cache" / "prints").glob("BTC_*.csv")})
    prow = []
    orig_fee = enginep.fee
    for (ds, dw) in sorted({(v[0], v[1]) for v in VERS.values()}):
        for vn, (fm, hm, cb) in VAR.items():
            enginep.fee = combo_fee if cb else orig_fee
            for coin in run.COINS:
                for d in days:
                    t0 = pd.Timestamp(d, tz="UTC") + pd.Timedelta(hours=8)
                    f = fr[(fr.coin == coin) & (fr.t == t0)]
                    if not len(f):
                        continue
                    x = enginep.trade_p(coin, d, "IC", ds, dw, 7, fee_mult=fm, hs_mult=hm)
                    if x and x["exit"] <= run.LAST:
                        prow.append({**x, "ds": ds, "dw": dw, "var": vn, "pct": float(f.pct.iloc[0]),
                                     "pct_ok": bool(f.pct_ok.iloc[0])})
    enginep.fee = orig_fee
    p = pd.DataFrame(prow)
    p.to_csv(OUT / "plateau_p_trades.csv.gz", index=False)

    # score
    res = []
    for vid, (ds, dw, cut) in VERS.items():
        for eng, tr in (("M", m), ("P", p)):
            for vn in VAR:
                g = tr[(tr.ds == ds) & (tr.dw == dw) & (tr["var"] == vn)]
                g = g[g.pct_ok] if cut == 0.50 else g[g.pct >= cut - 1e-9]  # 50 = round 14 F2 as coded
                periods = (("design", g[g.entry < run.SPLIT]), ("validation", g[g.entry >= run.SPLIT])) if eng == "M" \
                    else (("prints", g),)
                for per, h in periods:
                    res.append({"id": vid, "short": ds, "wing": dw, "cut": cut, "engine": eng, "cost": vn, "period": per,
                                **stats(h)})
    res = pd.DataFrame(res)
    res.to_csv(OUT / "plateau_table.csv", index=False)

    # check: P00 with both F2 definitions
    g = m[(m.ds == 0.30) & (m.dw == 0.10) & (m["var"] == "base")]
    a, b = g[g.pct_ok], g[g.pct >= 0.5]
    chk = {"pct_ok n/val": (len(a[a.entry < run.SPLIT]), len(a[a.entry >= run.SPLIT])),
           "pct>=.5 n/val": (len(b[b.entry < run.SPLIT]), len(b[b.entry >= run.SPLIT])),
           "val meanR pct_ok": round(a[a.entry >= run.SPLIT].R.mean(), 4), "val meanR pct>=.5": round(b[b.entry >= run.SPLIT].R.mean(), 4)}
    print("P00 check", chk)
    v = a[a.entry >= run.SPLIT]
    print("P00 val bootstrap p5", round(run.boot_p5(v, 7), 4))
    print(res[(res.cost == "base")].to_string(index=False, columns=["id", "engine", "period", "n", "win", "be", "meanR", "PF"]))


if __name__ == "__main__":
    main()
