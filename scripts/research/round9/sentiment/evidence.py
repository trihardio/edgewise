"""Round 9: do the sentiment percentiles, CPI/PPI and the vol-shock line say anything about the next 1-3 months?

Design (fixed before looking at results):
- month-end signals from 2007-12 (percentile needs a year of history), non-overlapping: 1-month forward return from
  every month-end, 3-month forward return from quarter-ends only;
- markets: S&P 500 (^GSPC, entry at the signal day's close) and IHSG (^JKSE, entry at the first IHSG close AFTER the
  signal day: the US close is not known to Jakarta before it);
- tercile cuts of each oriented signal (100 = most risk-on) are the 1/3 and 2/3 quantiles of 2007-2018 only;
  2019-2026 is the out-of-sample look and was not used for any choice;
- Spearman rho between signal and forward return, 95% interval from a circular block bootstrap (2,000 draws,
  block 3 months for 1m, 2 quarters for 3m), pairs kept together;
- CPI and PPI rows come from ALFRED vintages: the series exactly as known on each month-end (first release plus the
  revisions published by then). CPI release dates are the first ALFRED vintage that holds the month (checked against
  known BLS dates);
- release-day reaction: surprise = month-on-month change minus the mean of the 3 months before it, from the vintage of
  the release day itself. No consensus forecast is free, so this is a proxy.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import alfred

warnings.filterwarnings("ignore")
from edgewise.quant import sentiment as S
from edgewise.quant.data import closes

OUT = HERE.parents[3] / "data" / "results" / "research" / "round9" / "sentiment"
IS_END = pd.Timestamp("2018-12-31")
B = 2000
SERIES = ("CPIAUCSL", "CPILFESL", "PPIFIS", "PPIACO")
INFL = [r for r in S.ROWS if r.group == "Inflation"]
SENT = [r for r in S.ROWS if r.group != "Inflation" and r.key != "hy_oas"]  # hy_oas: 3 years only, cannot be tested
AVG_KEYS = [r.key for r in SENT if r.average]
MIN_AVG_ROWS = 8


def period(t: pd.Timestamp) -> str:
    return "IS 2007-2018" if t <= IS_END else "OOS 2019-2026"


def summ(x: pd.Series) -> dict:
    x = x.dropna()
    return {"n": len(x), "mean": 100 * x.mean() if len(x) else np.nan, "median": 100 * x.median() if len(x) else np.nan,
            "pct_pos": 100 * (x > 0).mean() if len(x) else np.nan}


def spearman(x: np.ndarray, y: np.ndarray, block: int, seed: int = 0) -> tuple[float, float, float]:
    n = len(x)
    if n < 12:
        return np.nan, np.nan, np.nan
    rho = float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    idx = ((rng.integers(0, n, (B, nb))[:, :, None] + np.arange(block)) % n).reshape(B, -1)[:, :n]
    rx, ry = rankdata(x[idx], axis=1), rankdata(y[idx], axis=1)
    rx -= rx.mean(1, keepdims=True)
    ry -= ry.mean(1, keepdims=True)
    r = (rx * ry).sum(1) / np.sqrt((rx**2).sum(1) * (ry**2).sum(1))
    lo, hi = np.nanpercentile(r, [2.5, 97.5])
    return rho, float(lo), float(hi)


# ---- month-end panel -----------------------------------------------------------------------------------------------
def month_ends() -> list[pd.Timestamp]:
    idx = closes("^GSPC").loc["2007-01-01":].index
    me = list(pd.Series(idx, index=idx).groupby([idx.year, idx.month]).last())
    today = pd.Timestamp.today()
    return [t for t in me if (t.year, t.month) != (today.year, today.month)]  # the running month has no month-end yet


def infl_raw(vint: dict[str, dict[pd.Timestamp, pd.Series]], t: pd.Timestamp) -> dict[str, pd.Series]:
    cpi, core, ppi, aco = (vint[s][t] for s in SERIES)
    return {"cpi_yoy": S.yoy(cpi).dropna(), "core_accel": S.core_accel(core).dropna(), "ppi_fd_yoy": S.yoy(ppi).dropna(),
            "ppi_minus_cpi": (S.yoy(ppi) - S.yoy(cpi)).dropna(), "ppiaco_yoy": S.yoy(aco).dropna()}


def build_panel(me: list[pd.Timestamp], infl: bool = True) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(oriented percentiles incl. 'avg', raw state variables) per month-end."""
    ks = {r.key: S.known(r) for r in SENT}
    sign = {r.key: r.sign for r in S.ROWS}
    vint = {s: alfred.vintages(s, me) for s in SERIES} if infl else {}
    pct, raw = [], []
    for t in me:
        p = {k: S.pct_at(ks[k], sign[k], t) for k in ks}
        used = [p[k] for k in AVG_KEYS if p[k] is not None]
        p["avg"] = float(np.mean(used)) if len(used) >= MIN_AVG_ROWS else None
        ir = infl_raw(vint, t) if infl else {k: pd.Series(dtype=float) for k in ("cpi_yoy", "core_accel", "ppi_fd_yoy", "ppi_minus_cpi", "ppiaco_yoy")}
        for k, s in ir.items():
            p[k] = S.pct_at(s, sign[k], s.index[-1]) if len(s) else None
        pct.append(p)
        cy = ir["cpi_yoy"]
        raw.append({"core_accel": ir["core_accel"].iloc[-1] if len(ir["core_accel"]) else np.nan,
                    "cpi_yoy_3m_chg": cy.iloc[-1] - cy.iloc[-4] if len(cy) > 3 else np.nan})
    return pd.DataFrame(pct, index=me).astype(float), pd.DataFrame(raw, index=me)


def forward_returns(me: list[pd.Timestamp]) -> pd.DataFrame:
    spx, ihsg = closes("^GSPC"), closes("^JKSE")
    ipos = ihsg.index.searchsorted(pd.DatetimeIndex(me), side="right")  # first IHSG close strictly after the signal day
    ipx = pd.Series([ihsg.iloc[i] if i < len(ihsg) else np.nan for i in ipos], index=me)
    out = pd.DataFrame(index=me, dtype=float)
    for h, name in ((1, "1m"), (3, "3m")):
        out[f"spx_{name}"] = spx.reindex(me).shift(-h) / spx.reindex(me) - 1
        out[f"ihsg_{name}"] = ipx.shift(-h) / ipx - 1
    qe = pd.Series([t.month % 3 == 0 for t in me], index=me)
    for m in ("spx", "ihsg"):
        out.loc[~qe, f"{m}_3m"] = np.nan  # 3-month returns only from quarter-ends: windows never overlap
    return out


# ---- tables --------------------------------------------------------------------------------------------------------
def tercile_tables(sig: pd.DataFrame, fwd: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    rows = []
    for k in keys:
        x = sig[k].dropna()
        ins = x[x.index <= IS_END]
        if len(ins) < 30:
            continue
        c1, c2 = np.quantile(ins, [1 / 3, 2 / 3])
        terc = pd.cut(x, [-np.inf, c1, c2, np.inf], labels=["low", "middle", "high"])
        for hor in ("1m", "3m"):
            for mkt in ("spx", "ihsg"):
                r = fwd[f"{mkt}_{hor}"].reindex(x.index)
                for per, mask in (("IS 2007-2018", x.index <= IS_END), ("OOS 2019-2026", x.index > IS_END), ("All", np.ones(len(x), bool))):
                    for lab in ("low", "middle", "high", "all"):
                        sel = mask if lab == "all" else mask & (terc == lab)
                        rows.append({"signal": k, "horizon": hor, "market": mkt.upper(), "period": per, "tercile": lab,
                                     "cut_low": c1, "cut_high": c2, **summ(r[sel])})
    return pd.DataFrame(rows)


def spearman_tables(sig: pd.DataFrame, fwd: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    rows = []
    for k in keys:
        for hor, block in (("1m", 3), ("3m", 2)):
            for mkt in ("spx", "ihsg"):
                d = pd.concat([sig[k], fwd[f"{mkt}_{hor}"]], axis=1, keys=["x", "y"]).dropna()
                for per, mask in (("IS 2007-2018", d.index <= IS_END), ("OOS 2019-2026", d.index > IS_END), ("All", np.ones(len(d), bool))):
                    s = d[mask]
                    rho, lo, hi = spearman(s["x"].to_numpy(), s["y"].to_numpy(), block)
                    rows.append({"signal": k, "horizon": hor, "market": mkt.upper(), "period": per, "n": len(s),
                                 "rho": rho, "ci_lo": lo, "ci_hi": hi, "method": f"circular block bootstrap b={block}, {B} draws"})
    t = pd.DataFrame(rows)
    # consistent = in-sample interval excludes 0 AND the out-of-sample estimate has the same sign
    key = ["signal", "horizon", "market"]
    ins = t[t.period == "IS 2007-2018"].set_index(key)
    oos = t[t.period == "OOS 2019-2026"].set_index(key)
    ok = ((ins.ci_lo > 0) | (ins.ci_hi < 0)) & (np.sign(ins.rho) == np.sign(oos.rho))
    t["consistent"] = [bool(ok.get((r.signal, r.horizon, r.market), False)) if r.period == "All" else None
                       for r in t.itertuples()]
    return t


def state_tables(raw: pd.DataFrame, fwd: pd.DataFrame) -> pd.DataFrame:
    rows = []
    states = {"core_accel": ("accelerating", "cooling", raw["core_accel"] > 0),
              "cpi_yoy_3m_chg": ("rising", "falling", raw["cpi_yoy_3m_chg"] > 0)}
    for k, (a, b, up) in states.items():
        ok = raw[k].notna()
        for hor in ("1m", "3m"):
            for mkt in ("spx", "ihsg"):
                r = fwd[f"{mkt}_{hor}"]
                for per, mask in (("IS 2007-2018", raw.index <= IS_END), ("OOS 2019-2026", raw.index > IS_END), ("All", np.ones(len(raw), bool))):
                    for lab, sel in ((a, up), (b, ~up)):
                        rows.append({"state": k, "horizon": hor, "market": mkt.upper(), "period": per, "group": lab,
                                     **summ(r[sel & ok & mask])})
    return pd.DataFrame(rows)


# ---- CPI release-day reaction --------------------------------------------------------------------------------------
def release_table() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    rel = pd.read_csv(OUT / "cpi_release_dates.csv", parse_dates=["ref_month", "release_date"])
    spx, ihsg = closes("^GSPC"), closes("^JKSE")
    spx.index, ihsg.index = spx.index.as_unit("ns"), ihsg.index.as_unit("ns")
    rs, ri = spx.pct_change(), ihsg.pct_change()
    recs = []
    for m, d in zip(rel.ref_month.dt.as_unit("ns"), rel.release_date.dt.as_unit("ns"), strict=True):
        rec = {"ref_month": m, "release": d, "lag_days": (d - m).days}
        for name, sid in (("headline", "CPIAUCSL"), ("core", "CPILFESL")):
            v = np.log(S.monthly(alfred.vintage(sid, d))).diff() * 100  # calendar months: the Oct-2025 gap stays a gap
            pos = v.index.get_loc(m)
            rec[f"surprise_{name}"] = v.iloc[pos] - v.iloc[pos - 3 : pos].mean(skipna=False)  # NaN if any month is missing
            rec[f"mom_{name}"] = v.iloc[pos]
        i = spx.index.searchsorted(d)  # first session on or after the release day: 08:30 ET is before the open
        rec["spx_day"] = rs.iloc[i] if i < len(spx) else np.nan
        rec["spx_next"] = rs.iloc[i + 1] if i + 1 < len(spx) else np.nan
        j = ihsg.index.searchsorted(d, side="right")  # first Jakarta session after the release
        rec["ihsg_after"] = ri.iloc[j] if j < len(ihsg) else np.nan
        k = ihsg.index.searchsorted(d)  # Jakarta session of the release date itself: closes before 08:30 ET
        rec["ihsg_before"] = ri.iloc[k] if k < len(ihsg) and ihsg.index[k] == d else np.nan
        recs.append(rec)
    df = pd.DataFrame(recs).set_index("release")
    base = {"spx": rs.loc["2007-12-01":], "ihsg": ri.loc["2007-12-01":]}
    rows, cors = [], []
    for sname in ("headline", "core"):
        sur = df[f"surprise_{sname}"]
        for col, lab in (("spx_day", "S&P release-day session"), ("spx_next", "S&P next session"),
                         ("ihsg_after", "IHSG first session after release"), ("ihsg_before", "IHSG session before release (placebo)")):
            for per, mask in (("IS 2007-2018", df.index <= IS_END), ("OOS 2019-2026", df.index > IS_END), ("All", np.ones(len(df), bool))):
                for g, sel in (("hot (surprise > 0)", sur > 0), ("cool (surprise <= 0)", sur <= 0), ("all releases", sur.notna())):
                    rows.append({"surprise": sname, "reaction": lab, "period": per, "group": g, **summ(df.loc[sel & mask, col])})
                d = pd.concat([sur, df[col]], axis=1, keys=["x", "y"]).dropna()
                d = d[mask[df.index.get_indexer(d.index)]]
                rho, lo, hi = spearman(d["x"].to_numpy(), d["y"].to_numpy(), 1)
                hot, cool = df.loc[(sur > 0) & mask, col].dropna(), df.loc[(sur <= 0) & mask, col].dropna()
                se = np.sqrt(hot.var() / len(hot) + cool.var() / len(cool)) if len(hot) > 1 and len(cool) > 1 else np.nan
                cors.append({"surprise": sname, "reaction": lab, "period": per, "n": len(d), "rho": rho, "ci_lo": lo,
                             "ci_hi": hi, "hot_minus_cool_pct": 100 * (hot.mean() - cool.mean()),
                             "welch_t": (hot.mean() - cool.mean()) / se if np.isfinite(se) else np.nan})
    for mk, s in base.items():
        rows.append({"surprise": "-", "reaction": f"all {mk.upper()} sessions 2007-12 to now", "period": "All",
                     "group": "baseline", **summ(s)})
    return pd.DataFrame(rows), pd.DataFrame(cors), df


# ---- vol-shock episodes --------------------------------------------------------------------------------------------
def shock_table() -> pd.DataFrame:
    spx, ihsg = closes("^GSPC"), closes("^JKSE")
    eps = {"SPX": pd.DatetimeIndex(S.vol_shock(spx)["episodes"]), "IHSG": pd.DatetimeIndex(S.vol_shock(ihsg)["episodes"])}
    rows = []
    for ek, starts in eps.items():
        for mk, px in (("SPX", spx), ("IHSG", ihsg)):
            if ek == "IHSG" and mk == "SPX":
                continue
            for n in (21, 63):
                fr = px.shift(-n) / px - 1
                if ek == mk:
                    r = fr.reindex(starts)
                else:  # US episode, Jakarta market: enter at the first IHSG close after the US start day
                    pos = px.index.searchsorted(starts, side="right")
                    r = pd.Series([fr.iloc[i] if i < len(fr) and d >= px.index[0] else np.nan for i, d in zip(pos, starts, strict=True)],
                                  index=starts)  # no IHSG history before 1990
                for per, lo, hi in (("pre-2007", "1900", "2006-12-31"), ("IS 2007-2018", "2007", "2018-12-31"),
                                    ("OOS 2019-2026", "2019", "2030"), ("2007-2026", "2007", "2030")):
                    sel = r.loc[lo:hi]
                    base = fr.loc[lo:hi]
                    rows.append({"episodes_on": ek, "market": mk, "sessions_ahead": n, "period": per, **summ(sel),
                                 **{f"all_days_{k}": v for k, v in summ(base).items() if k != "n"}})
    return pd.DataFrame(rows)


def main(mode: str = "all") -> None:
    """mode 'sent' = sentiment rows and vol-shock only (no ALFRED); 'all' adds the CPI/PPI rows and release days."""
    infl = mode == "all"
    OUT.mkdir(parents=True, exist_ok=True)
    me = month_ends()
    sig, raw = build_panel(me, infl)
    fwd = forward_returns(me)
    sig.to_csv(OUT / "signals_month_end.csv", index_label="date")
    keys = ["avg"] + [r.key for r in SENT] + ([r.key for r in INFL] if infl else [])
    tercile_tables(sig, fwd, keys).to_csv(OUT / "tercile_returns.csv", index=False)
    spearman_tables(sig, fwd, keys).to_csv(OUT / "spearman.csv", index=False)
    shock_table().to_csv(OUT / "vol_shock_returns.csv", index=False)
    print("months", len(me), "avg rows from", sig["avg"].first_valid_index().date())
    if not infl:
        return
    state_tables(raw, fwd).to_csv(OUT / "inflation_state_returns.csv", index=False)
    rows, cors, rel = release_table()
    rows.to_csv(OUT / "release_day_returns.csv", index=False)
    cors.to_csv(OUT / "release_day_spearman.csv", index=False)
    rel.to_csv(OUT / "cpi_releases_with_surprise.csv")
    # vintage vs revised-FRED-with-45-day-lag percentiles, same month-ends
    cmp = []
    for r in INFL:
        a = pd.Series({t: S.pct_at(S.known(r), r.sign, t) for t in me}, dtype=float)
        d = pd.concat([a, sig[r.key]], axis=1, keys=["lag45_revised", "vintage"]).dropna()
        diff = (d.iloc[:, 0] - d.iloc[:, 1]).abs()
        cmp.append({"row": r.key, "n": len(d), "corr": d.corr().iloc[0, 1], "mean_abs_diff_pts": diff.mean(),
                    "share_diff_over_10": (diff > 10).mean()})
    pd.DataFrame(cmp).to_csv(OUT / "vintage_vs_lag45.csv", index=False)
    print("CPI release lag days: median", rel.lag_days.median(), "max", rel.lag_days.max(), "share > 45:",
          round((rel.lag_days > 45).mean(), 3))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
