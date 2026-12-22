"""F2: iron condors only when DVOL is rich against a HAR-style forecast of next-week realised vol.

Trades: round 14 W3 engine M `m_trades.csv.gz` (variant base = every day 08:00 UTC; x2 = Fridays). Forecast: per
coin OLS of log RV(next h days) on log RV(1d, 7d, 30d), RV from Deribit perp hourly opens (round 14 cache), fitted on
decisions whose target window ends before 2023-01-01. ratio = DVOL / (100 x forecast). One position per coin at a time.
Writes out/f2_versions.csv and out/f2/<V>.csv. `--val` also scores validation (finalists only)."""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=UserWarning)
HERE = Path(__file__).resolve().parent
W3 = HERE.parents[1] / "round14" / "w3_options"
DESIGN_END = pd.Timestamp("2023-01-01", tz="UTC")
OUT = HERE / "out" / "f2"
OUT.mkdir(parents=True, exist_ok=True)


def forecast(coin: str, h: int) -> pd.DataFrame:
    p = pd.read_csv(W3 / "cache" / f"perp_1h_{coin}.csv", index_col=0, parse_dates=True)["perp_open"]
    p = p[~p.index.duplicated()].asfreq("1h").ffill()
    r2 = np.log(p).diff() ** 2
    # daily variance for the 24 hours ending at 08:00 (bar opens 08:00 the previous day .. 07:00 that day: returns
    # between opens up to the 08:00 open are known at 08:00)
    v = r2.rolling(24).sum()
    v = v[v.index.hour == 8]
    ann = 365.0
    rv1 = np.sqrt(v * ann)
    rv7 = np.sqrt(v.rolling(7).mean() * ann)
    rv30 = np.sqrt(v.rolling(30).mean() * ann)
    fut = np.sqrt(v[::-1].rolling(h).mean()[::-1].shift(-h) * ann)      # days t+1 .. t+h (windows ending t+1..t+h)
    df = pd.DataFrame({"rv1": rv1, "rv7": rv7, "rv30": rv30, "fut": fut}).dropna(subset=["rv1", "rv7", "rv30"])
    X = np.log(df[["rv1", "rv7", "rv30"]].clip(lower=1e-4))
    X.insert(0, "c", 1.0)
    fit = df.index + pd.Timedelta(days=h) < DESIGN_END
    fit &= df["fut"].notna()
    beta, *_ = np.linalg.lstsq(X[fit].to_numpy(), np.log(df.loc[fit, "fut"]).to_numpy(), rcond=None)
    df["f"] = np.exp(X.to_numpy() @ beta)
    df.attrs["beta"] = beta.round(3).tolist()
    return df


def dvol_med365(coin: str) -> pd.Series:
    d = pd.read_csv(W3 / "cache" / f"dvol_1h_{coin}.csv", index_col=0, parse_dates=True)["dvol"]
    # the 08:00 value = close of the candle opening 07:00 (V36 spec); the cache stores rows by open time
    d8 = d[d.index.hour == 7]
    d8.index = d8.index + pd.Timedelta(hours=1)
    med = d8.shift(1).rolling(365, min_periods=90).median()
    return pd.DataFrame({"d8": d8, "med": med})


def one_at_a_time(t: pd.DataFrame) -> pd.DataFrame:
    keep, busy = [], {}
    for r in t.sort_values("entry").itertuples():
        if r.entry < busy.get(r.coin, pd.Timestamp(0, tz="UTC")):
            continue
        keep.append(r.Index)
        busy[r.coin] = r.exit
    return t.loc[keep]


def load(combo: str) -> pd.DataFrame:
    m = pd.read_csv(W3 / "out" / "m_trades.csv.gz", parse_dates=["entry", "exit"])
    m = m[m.combo == combo]
    b, x2 = m[m.variant == "base"].copy(), m[m.variant == "x2"]
    j = b.merge(x2[["coin", "entry", "pnl", "R"]], on=["coin", "entry"], how="left", suffixes=("", "_x2"))
    j["drag"] = (j["pnl"] - j["pnl_x2"]) / j["credit"]
    med = j[j.entry < DESIGN_END].groupby("coin")["drag"].median()
    est = j["pnl"] - j["coin"].map(med) * j["credit"]
    j["pnl2"] = j["pnl_x2"].where(j["pnl_x2"].notna(), est)
    j["R2"] = j["pnl2"] / j["maxloss"]
    return j


def stats(t: pd.DataFrame, col: str = "R") -> dict:
    if t.empty:
        return {"n": 0}
    R = t[col].to_numpy(float)
    w, ls = R[R > 0], R[R <= 0]
    wk = t.groupby(t.entry.dt.to_period("W"))[col].sum()
    rng = np.random.default_rng(16)
    g = t.groupby(t.entry.dt.floor("D"))[col].agg(["sum", "count"])
    k = rng.integers(0, len(g), (5000, len(g)))
    bm = g["sum"].to_numpy()[k].sum(1) / g["count"].to_numpy()[k].sum(1)
    top10 = wk.nlargest(10).index
    return {"n": len(t), "win": (R > 0).mean(), "be_win": abs(ls.mean()) / (w.mean() + abs(ls.mean())) if len(ls) and len(w) else np.nan,
            "meanR": R.mean(), "pf": w.sum() / abs(ls.sum()) if ls.sum() < 0 else np.inf, "boot5": np.percentile(bm, 5),
            "noTop10wk": t.loc[~t.entry.dt.to_period("W").isin(top10), col].mean(),
            "per_year": len(t) / max((t.entry.max() - t.entry.min()).days / 365.25, 0.5),
            "BTC": t.loc[t.coin == "BTC", col].mean(), "ETH": t.loc[t.coin == "ETH", col].mean()}


VERS = {  # name: (combo, horizon days, percentile, fridays only, also V36 filter)
    "V21": ("IC|0.3|0.1|7|hold", 7, 50, False, False),
    "V22": ("IC|0.3|0.1|7|hold", 7, 67, False, False),
    "V23": ("IC|0.2|0.05|7|hold", 7, 50, False, False),
    "V24": ("IC|0.3|0.1|7|hold", 7, 50, True, False),
    "V25": ("IC|0.3|0.1|7|hold", 7, 50, True, True),
    "V26": ("IC|0.3|0.1|28|hold", 28, 50, False, False),
}


def build(name: str):
    combo, h, pct, fri, v36 = VERS[name]
    t = load(combo)
    parts = []
    for coin in ("BTC", "ETH"):
        f = forecast(coin, h)
        dv = dvol_med365(coin)
        x = t[t.coin == coin].copy()
        x["f"] = f["f"].reindex(x.entry).to_numpy()
        x["d8"] = dv["d8"].reindex(x.entry).to_numpy()
        x["med"] = dv["med"].reindex(x.entry).to_numpy()
        x["ratio"] = x["dvol"] / (100 * x["f"])
        thr = np.nanpercentile(x.loc[x.entry < DESIGN_END, "ratio"], pct)
        x["thr"] = thr
        x["beta"] = str(f.attrs["beta"])
        parts.append(x)
    x = pd.concat(parts)
    x["sig"] = x["ratio"] >= x["thr"]
    if fri:
        x["sig"] &= x.entry.dt.dayofweek == 4
    if v36:
        x["sig"] &= x["dvol"] >= x["med"]
    return x


def controls(x: pd.DataFrame, real: pd.DataFrame, seed: int = 16) -> tuple[float, float]:
    """(a) random entry days, same coin and count, one at a time (mean of 200 draws); (b) signal days shifted by a
    random 1-7 days (either way), one at a time (mean of 200 draws)."""
    rng = np.random.default_rng(seed)
    base = x.dropna(subset=["R"])
    a, b = [], []
    by = {c: g.set_index("entry") for c, g in base.groupby("coin")}
    for _ in range(200):
        ra, rb = [], []
        for c, g in real.groupby("coin"):
            pool = by[c]
            pick = pool.sample(len(g) * 2, replace=True, random_state=int(rng.integers(1e9))).reset_index()
            ra.append(one_at_a_time(pick).head(len(g)))
            sh = g.entry + pd.to_timedelta(rng.integers(1, 8, len(g)) * rng.choice([-1, 1], len(g)), unit="D")
            q = pool.reindex(pd.DatetimeIndex(sh.to_numpy(), name="entry")).dropna(subset=["R"]).reset_index()
            rb.append(one_at_a_time(q))
        a.append(pd.concat(ra)["R"].mean())
        b.append(pd.concat(rb)["R"].mean())
    return float(np.mean(a)), float(np.mean(b))


def main(val: bool, only: list[str]) -> None:
    rows = []
    for nm in (only or list(VERS)):
        x = build(nm)
        tr = one_at_a_time(x[x.sig & x.R.notna()])
        tr.to_csv(OUT / f"{nm}.csv", index=False)
        for per in (("design", "validation") if val else ("design",)):
            sub = tr[tr.entry < DESIGN_END] if per == "design" else tr[tr.entry >= DESIGN_END]
            xs = x[x.entry < DESIGN_END] if per == "design" else x[x.entry >= DESIGN_END]
            s1, s2 = stats(sub), stats(sub, "R2")
            ca, cb = controls(xs, sub)
            rows.append({"version": nm, "period": per, **{k: s1[k] for k in s1}, "meanR_2x": s2.get("meanR"),
                         "ctrl_random": ca, "ctrl_shift": cb, "thr": float(x["thr"].iloc[0])})
            if per == "validation":
                for y, g in sub.groupby(sub.entry.dt.year):
                    rows.append({"version": nm, "period": f"val{y}", **stats(g), "meanR_2x": stats(g, "R2")["meanR"]})
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "out" / ("f2_versions_val.csv" if val else "f2_versions.csv"), index=False)
    cols = ["version", "period", "n", "win", "be_win", "meanR", "meanR_2x", "pf", "boot5", "noTop10wk", "ctrl_random",
            "ctrl_shift", "BTC", "ETH"]
    print(df[[c for c in cols if c in df]].round(3).to_string(index=False))


if __name__ == "__main__":
    main("--val" in sys.argv, [a for a in sys.argv[1:] if a.startswith("V")])
