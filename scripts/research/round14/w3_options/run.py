"""W3 runner. Step 1 builds every engine-M trade (all days, all combos, 4 cost variants) and every engine-Q trade
(all snapshots, hold combos, 2 cost variants) into out/. Step 2 scores the versions of PREREG.md.

  .venv/bin/python -I run.py build          # trades (slow, parallel)
  .venv/bin/python -I run.py score design   # design-period tables only (before stage 2 is chosen)
  .venv/bin/python -I run.py score all      # design + validation, controls, finalists
"""

from __future__ import annotations

import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from common import HERE, OUT  # noqa: E402

COINS = ("BTC", "ETH")
SPLIT = pd.Timestamp("2023-01-01", tz="UTC")
LAST = pd.Timestamp("2026-12-11 08:00", tz="UTC")
M_START = pd.Timestamp("2021-04-02 08:00", tz="UTC")
VARIANTS = {"base": (1.0, 1.0, False), "x2": (2.0, 2.0, False), "s2": (1.0, 2.0, False), "combo": (1.0, 1.0, True)}

# version: (structure, short, wing, tenor, filter, management); structure "SW" = regime switch
V = {
    "V01": ("PCS", .20, .05, 7, "F0", "hold"), "V02": ("CCS", .20, .05, 7, "F0", "hold"),
    "V03": ("IC", .20, .05, 7, "F0", "hold"), "V04": ("PCS", .20, .05, 28, "F0", "hold"),
    "V05": ("CCS", .20, .05, 28, "F0", "hold"), "V06": ("IC", .20, .05, 28, "F0", "hold"),
    "V07": ("IC", .10, .03, 7, "F0", "hold"), "V08": ("IC", .30, .10, 7, "F0", "hold"),
    "V09": ("IC", .10, .03, 28, "F0", "hold"), "V10": ("IC", .30, .10, 28, "F0", "hold"),
    "V11": ("IC", .20, .05, 7, "F0", "TP50"), "V12": ("IC", .20, .05, 7, "F0", "SL2x"),
    "V13": ("IC", .20, .05, 7, "F0", "TP50+SL2x"), "V14": ("IC", .20, .05, 28, "F0", "TP50"),
    "V15": ("IC", .20, .05, 28, "F0", "SL2x"), "V16": ("IC", .20, .05, 28, "F0", "TP50+SL2x"),
    "V17": ("PCS", .20, .05, 28, "F0", "TP50"), "V18": ("PCS", .20, .05, 28, "F0", "TP50+SL2x"),
    "V19": ("IC", .20, .05, 7, "F1", "hold"), "V20": ("IC", .20, .05, 28, "F1", "hold"),
    "V21": ("IC", .20, .05, 7, "F2", "hold"), "V22": ("IC", .20, .05, 28, "F2", "hold"),
    "V23": ("SW", .20, .05, 7, "F3", "hold"), "V24": ("SW", .20, .05, 28, "F3", "hold"),
    "V25": ("CCS", .20, .05, 7, "F4bear", "hold"), "V26": ("CCS", .20, .05, 28, "F4bear", "hold"),
    "V27": ("PCS", .20, .05, 7, "F4bull", "hold"), "V28": ("PCS", .20, .05, 28, "F4bull", "hold"),
    "V29": ("SW", .20, .05, 7, "F5", "hold"), "V30": ("SW", .20, .05, 28, "F5", "hold"),
    "V31": ("PCS", .20, .05, 7, "F1", "hold"), "V32": ("CCS", .20, .05, 7, "F1", "hold"),
    "V33": ("PCS", .20, .05, 28, "F1", "hold"), "V34": ("CCS", .20, .05, 28, "F1", "hold"),
}
STAGE2_FILE = HERE / "stage2.py"
if STAGE2_FILE.exists():  # stage-2 versions, written after the design read (see stage2.md)
    exec(STAGE2_FILE.read_text())  # noqa: S102 - our own file, defines V.update({...})
SW = {"bull": "PCS", "bear": "CCS", "mixed": "IC"}


def parent(v: str) -> str | None:
    st, ds, dw, ten, flt, mg = V[v]
    if flt == "F0":
        return None
    for k, (st2, ds2, dw2, ten2, flt2, mg2) in V.items():
        if flt2 == "F0" and (st2 == ("IC" if st == "SW" else st)) and (ds2, dw2, ten2, mg2) == (ds, dw, ten, mg):
            return k
    return None


def combos() -> list[tuple]:
    out = set()
    for st, ds, dw, ten, flt, mg in V.values():
        for s in (["PCS", "CCS", "IC"] if st == "SW" else [st]):
            out.add((s, ds, dw, ten, mg))
    return sorted(out)


# ---------------------------------------------------------------------------------------------------------- build
def _job_m(args):
    import sim
    coin, combo = args
    st, ds, dw, ten, mg = combo
    days = pd.date_range(M_START, LAST - pd.Timedelta(days=ten), freq="D")
    rows = []
    for vname, (fm, hm, cb) in VARIANTS.items():
        for d in (days if vname == "base" else days[days.weekday == 4]):  # stress variants: Friday entries only
            r = sim.trade_m(coin, d, st, ds, dw, ten, mg, fee_mult=fm, hs_mult=hm, combo=cb)
            if r:
                rows.append({**r, "variant": vname, "combo": "|".join(map(str, combo))})
    return rows


def _job_p(args):
    import enginep
    coin, combo = args
    st, ds, dw, ten, mg = combo
    rows = []
    days = sorted({p.stem.split("_")[1] for p in (HERE / "cache" / "prints").glob(f"{coin}_*.csv")})
    for day in days:
        for vname, (fm, hm) in {"base": (1.0, 1.0), "x2": (2.0, 2.0)}.items():
            r = enginep.trade_p(coin, day, st, ds, dw, ten, fee_mult=fm, hs_mult=hm)
            if r and r["exit"] <= LAST:
                rows.append({**r, "variant": vname, "combo": "|".join(map(str, combo))})
    return rows, dict(enginep.SKIPS)


def build(only_p: bool = False) -> None:
    cs = combos()
    jobs = [(c, k) for c in COINS for k in cs]
    with Pool(8) as pool:
        m = [] if only_p else [r for rows in pool.map(_job_m, jobs) for r in rows]
        res = pool.map(_job_p, [(c, k) for c, k in jobs if k[4] == "hold"])
    q = [r for rows, _ in res for r in rows]
    if not only_p:
        pd.DataFrame(m).to_csv(OUT / "m_trades.csv.gz", index=False)
    pd.DataFrame(q).to_csv(OUT / "p_trades.csv.gz", index=False)
    print("engine M trades", len(m), "engine P trades", len(q))


# ---------------------------------------------------------------------------------------------------------- features
def features(times: pd.DatetimeIndex, coin: str) -> pd.DataFrame:
    import sim
    reg = pd.read_csv(HERE.parent / "regimes_crypto.csv", index_col=0, parse_dates=True)["regime"]
    fx = sim.S[coin]["delivery"]
    fx = fx[fx.index >= "2020-01-01"]
    dvh = sim.S[coin]["dvol"]
    dv08 = dvh[dvh.index.hour == 8]
    out = []
    for t in times:
        dv = float(dvh.get(t, np.nan))
        f = fx[fx.index <= t].iloc[-31:]
        ok = len(f) == 31 and (f.index[-1] - f.index[0]) <= pd.Timedelta(days=31)
        rv = float(np.log(f).diff().dropna().std() * np.sqrt(365) * 100) if ok else np.nan
        h = dv08[(dv08.index < t) & (dv08.index >= t - pd.Timedelta(days=365))]
        pct_ok = bool(len(h) >= 90 and dv >= h.median()) if np.isfinite(dv) else False
        lab = reg.get((t.normalize() - pd.Timedelta(days=1)), "none")
        out.append({"t": t, "coin": coin, "dvol": dv, "rv30": rv, "vrp": dv - rv, "pct_ok": pct_ok, "regime": lab})
    return pd.DataFrame(out)


def select(trades: pd.DataFrame, feats: pd.DataFrame, v: str, entry_days: pd.DatetimeIndex) -> pd.DataFrame:
    """Trades of version v on the given entry days, after its filter (base, x2, s2, combo rows all kept)."""
    st, ds, dw, ten, flt, mg = V[v]
    fe = feats[feats.t.isin(entry_days)].copy()
    if flt == "F1" or flt == "F5":
        fe = fe[fe.vrp > 5]
    if flt == "F2":
        fe = fe[fe.pct_ok]
    if flt == "F4bear":
        fe = fe[fe.regime == "bear"]
    if flt == "F4bull":
        fe = fe[fe.regime == "bull"]
    fe = fe[fe.regime.isin(["bull", "bear", "mixed"])]
    fe["struct"] = fe.regime.map(SW) if st == "SW" else st
    fe["combo"] = [f"{s}|{ds}|{dw}|{ten}|{mg}" for s in fe.struct]
    out = trades.merge(fe[["t", "coin", "combo", "regime", "dvol", "vrp"]].rename(columns={"t": "entry", "dvol": "dvol_f"}),
                       on=["entry", "coin", "combo"])
    return out


# ---------------------------------------------------------------------------------------------------------- stats
def demo_dd(t: pd.DataFrame, risk: float) -> float:
    ev = sorted([(r.entry, 0, i) for i, r in enumerate(t.itertuples())] + [(r.exit, 1, i) for i, r in enumerate(t.itertuples())],
                key=lambda x: (x[0], -x[1]))
    eq, peak, dd, at_risk = 100_000.0, 100_000.0, 0.0, {}
    rr = t.R.to_numpy()
    for when, kind, i in ev:
        if kind == 0:
            at_risk[i] = risk * eq
        else:
            eq += rr[i] * at_risk.pop(i)
            peak = max(peak, eq)
            dd = max(dd, 1 - eq / peak)
    return dd


def boot_p5(t: pd.DataFrame, tenor: int, n: int = 5000, seed: int = 7) -> float:
    if len(t) < 5:
        return np.nan
    wk = ((t.entry - pd.Timestamp("2021-01-01", tz="UTC")).dt.days // 7).to_numpy()
    cl = wk // 4 if tenor == 28 else wk
    keys, inv = np.unique(cl, return_inverse=True)
    sums = np.bincount(inv, weights=t.R.to_numpy())
    cnts = np.bincount(inv)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(keys), size=(n, len(keys)))
    means = sums[idx].sum(1) / cnts[idx].sum(1)
    return float(np.percentile(means, 5))


def haircut0(t: pd.DataFrame) -> float:
    """Credit haircut h (share of the model credit) at which mean R reaches 0: pnl - h*credit over maxloss + h*credit."""
    p, c, m = t.pnl.to_numpy(), t.credit.to_numpy(), t.maxloss.to_numpy()
    f = lambda h: np.mean((p - h * c) / (m + h * c))  # noqa: E731
    lo, hi = -2.0, 1.0
    if f(lo) < 0 or f(hi) > 0:
        return np.nan
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return round((lo + hi) / 2, 3)


def stats(t: pd.DataFrame, tenor: int, alt: dict[str, pd.DataFrame] | None = None) -> dict:
    if not len(t):
        return {"n": 0}
    r = t.R
    win, loss = r[r > 0], r[r <= 0]
    yrs = max((t.entry.max() - t.entry.min()).days / 365.25, 0.25)
    wk = (t.entry - pd.Timestamp("2021-01-01", tz="UTC")).dt.days // 7
    best = wk.map(t.groupby(wk).R.sum()).rank(method="dense", ascending=False)
    m3 = t.assign(m=t.exit.dt.to_period("M")).groupby("m").R.sum()
    m3 = m3.reindex(pd.period_range(m3.index.min(), m3.index.max(), freq="M"), fill_value=0).rolling(3).sum()
    d = {"n": len(t), "days": t.entry.nunique(), "per_yr": round(len(t) / yrs, 1),
         "win": round(100 * len(win) / len(r), 1),
         "be_win": round(100 * (-loss.mean()) / (win.mean() - loss.mean()), 1) if len(win) and len(loss) else np.nan,
         "meanR": round(r.mean(), 4), "PF": round(win.sum() / -loss.sum(), 2) if loss.sum() < 0 else np.inf,
         "worstR": round(r.min(), 2), "p5": round(boot_p5(t, tenor), 4),
         "dd025": round(100 * demo_dd(t, 0.0025), 1), "dd1": round(100 * demo_dd(t, 0.01), 1),
         "worst3m_R": round(m3.min(), 2) if len(m3.dropna()) else np.nan,
         "no_best10wk": round(r[best > 10].mean(), 4),
         "rr_planned": round((t.credit / t.maxloss).mean(), 3), "haircut0": haircut0(t)}
    for c in COINS:
        d[f"mean_{c}"] = round(t[t.coin == c].R.mean(), 4) if (t.coin == c).any() else np.nan
    for k, a in (alt or {}).items():
        d[f"meanR_{k}"] = round(a.R.mean(), 4) if len(a) else np.nan
    return d


def score(mode: str) -> None:
    m = pd.read_csv(OUT / "m_trades.csv.gz", parse_dates=["entry", "exit"])
    q = pd.read_csv(OUT / "p_trades.csv.gz", parse_dates=["entry", "exit"])
    all_days = pd.date_range(M_START, LAST, freq="D")
    fridays = all_days[all_days.weekday == 4]
    feats = pd.concat([features(all_days, c) for c in COINS])
    qdays = pd.DatetimeIndex(sorted(q.entry.unique()))
    qfeats = feats[feats.t.isin(qdays)]
    feats.to_csv(OUT / "features_m.csv", index=False)
    periods = {"design": (M_START, SPLIT), "validation": (SPLIT, LAST + pd.Timedelta(days=1))}
    if mode == "design":
        periods = {"design": periods["design"]}
    rows, cells, years, qrows, ctl = [], [], [], [], []
    rng = np.random.default_rng(11)
    for v, (st, ds, dw, ten, flt, mg) in V.items():
        sel = select(m, feats, v, fridays)
        selq = select(q, qfeats, v, qdays) if mg == "hold" else None
        for pname, (a, b) in periods.items():
            inper = lambda x: x[(x.entry >= a) & (x.entry < b) & (x.exit <= LAST)]  # noqa: E731
            t = inper(sel)
            base = t[t.variant == "base"]
            alt = {k: t[t.variant == k] for k in ("x2", "s2", "combo")}
            d = {"version": v, "period": pname, **stats(base, ten, alt)}
            rows.append(d)
            for reg_, g in base.groupby("regime"):
                cells.append({"version": v, "period": pname, "regime": reg_, **stats(g, ten)})
            for y, g in base.groupby(base.entry.dt.year):
                years.append({"version": v, "period": pname, "year": y, "n": len(g), "meanR": round(g.R.mean(), 4),
                              "win": round(100 * (g.R > 0).mean(), 1), "sumR": round(g.R.sum(), 2)})
            if selq is not None:
                tq = inper(selq)
                bq = tq[tq.variant == "base"]
                qrows.append({"version": v, "period": pname, **stats(bq, ten, {"x2": tq[tq.variant == "x2"]})})
            # random-date control
            fr = feats.copy()
            fr = fr[fr.regime.isin(["bull", "bear", "mixed"])]
            fr["struct"] = fr.regime.map(SW) if st == "SW" else st
            fr["combo"] = [f"{s}|{ds}|{dw}|{ten}|{mg}" for s in fr.struct]
            mb = m[(m.variant == "base")].merge(fr[["t", "coin", "combo", "regime"]].rename(columns={"t": "entry"}),
                                                  on=["entry", "coin", "combo"])
            mb = inper(mb)
            need = base.groupby(["coin", "regime"]).size()
            means = []
            for _ in range(200):
                parts = []
                for (c, rg), n_ in need.items():
                    pool = mb[(mb.coin == c) & (mb.regime == rg)]
                    if len(pool):
                        parts.append(pool.R.to_numpy()[rng.integers(0, len(pool), n_)])
                if parts:
                    means.append(np.concatenate(parts).mean())
            if means and len(base):
                ctl.append({"version": v, "period": pname, "meanR": round(base.R.mean(), 4),
                            "ctl_median": round(float(np.median(means)), 4),
                            "pctile": round(100 * float(np.mean(np.array(means) < base.R.mean())), 1)})
    tag = "design" if mode == "design" else "all"
    pd.DataFrame(rows).to_csv(OUT / f"versions_{tag}.csv", index=False)
    pd.DataFrame(cells).to_csv(OUT / f"cells_{tag}.csv", index=False)
    pd.DataFrame(years).to_csv(OUT / f"years_{tag}.csv", index=False)
    pd.DataFrame(qrows).to_csv(OUT / f"q_versions_{tag}.csv", index=False)
    pd.DataFrame(ctl).to_csv(OUT / f"controls_{tag}.csv", index=False)
    print("scored", len(rows), "rows ->", tag)


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build(only_p=len(sys.argv) > 2 and sys.argv[2] == "p")
    else:
        score(sys.argv[2])
