"""Measure whether options-flow and positioning series predict the underlying (vault note "Options Flow" and friends).

    PYTHONPATH=src .venv/bin/python scripts/learn_optionsflow.py

Data (free): Cboe put/call volume (2006-11 on) and index histories VIX, VIX3M, VVIX, SKEW; Deribit DVOL (2021-03 on);
SPY, QQQ and ten large Nasdaq stocks via Yahoo; BTC via Binance. Network results cache under
data/cache/learn/optionsflow/ and the Edgewise data cache. Writes
vault/10-Strategies/assets/concepts/learn-optionsflow.json and prints a compact table.

Method (shared "learn" rules): the signal at day t uses data up to t's close; entry is the next day's open; forward
return = open[t+1+h] / open[t+1] - 1 (adjusted prices), worst drawdown = min(low[t+1..t+h]) / open[t+1] - 1. First 70%
of the days where the signal exists is in-sample (IS), the last 30% out-of-sample (OOS). The decile thresholds are
fixed by the task (trailing 252 observations, rank >= 0.9 or <= 0.1), nothing is fitted. Headline numbers use
NON-OVERLAPPING samples (a new trade only after the previous one has exited); the baseline is every day in the same
period (overlapping, so its interval is not shown, its own noise is small next to the conditional one). 95% intervals:
bootstrap for means (4000 resamples, seed 0), Wilson for hit rates.
Verdict per cell: direction = sign of (IS conditional mean - IS baseline). "supports" needs the IS AND the OOS interval
of the conditional mean to exclude the OOS/IS baseline on that side; "no edge" if the OOS interval covers the baseline
with at least 30 independent samples, or sits on the wrong side; "inconclusive" if n is small or only one period is significant. Every cell tried is in the
JSON; with this many cells, a few "supports" would appear by chance at 5% and a lone one is not evidence.
"""

from __future__ import annotations

import json
import time
from datetime import UTC, datetime
from math import sqrt
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data.market import DataError, load_ohlcv
from edgewise.quant import optionsflow as of

OUT = Path(__file__).resolve().parents[1] / "vault/10-Strategies/assets/concepts/learn-optionsflow.json"
HEADLINE_H = 10
HORIZONS = (5, 10, 20)
CRYPTO_H = (1, 3, 7)
BASKET = ["NASDAQ:AAPL", "NASDAQ:MSFT", "NASDAQ:NVDA", "NASDAQ:AMZN", "NASDAQ:GOOGL", "NASDAQ:META", "NASDAQ:TSLA",
          "NASDAQ:NFLX", "NASDAQ:AMD"]
COST = 0.0004  # config/markets.yaml us: slippage 2 bps per side, fees placeholder 0 -> 4 bps round trip
RNG = np.random.default_rng(0)


# data ----------------------------------------------------------------------------------------------------------------

def px(sym: str) -> pd.DataFrame:
    for k in range(4):  # Yahoo sometimes answers empty once
        try:
            d = load_ohlcv(sym, "1d", start="1990-01-01")
            break
        except DataError:
            if k == 3:
                raise
            time.sleep(3)
    d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
    return d[d.index < pd.Timestamp(datetime.now(UTC).date())]  # today's bar is unfinished


def bar_sanity(d: pd.DataFrame) -> dict[str, Any]:
    y = d.index.year
    flags = {"zero_volume": d["volume"] <= 0, "flat_bar": d["high"] == d["low"], "zero_open": d["open"] <= 0}
    out = {"n": len(d), "first": str(d.index[0].date()), "last": str(d.index[-1].date())}
    for k, f in flags.items():
        by = f.groupby(y).sum()
        out[k] = {"total": int(f.sum()), "by_year": {int(a): int(b) for a, b in by[by > 0].items()}}
    return out


def series_sanity(s: pd.Series, cal: pd.DatetimeIndex) -> dict[str, Any]:
    c = cal[(cal >= s.index[0]) & (cal <= s.index[-1])]
    miss = c.difference(s.index)
    return {"first": str(s.index[0].date()), "last": str(s.index[-1].date()), "n": len(s),
            "trading_days_missing": len(miss), "missing_by_year": {int(k): int(v) for k, v in
                                                                         pd.Series(miss.year).value_counts().sort_index().items()},
            "same_as_prev_day": int((s.diff() == 0).sum()), "nonpositive": int((s <= 0).sum())}


# evaluation ----------------------------------------------------------------------------------------------------------

def outcomes(d: pd.DataFrame, h: int) -> pd.DataFrame:
    o, lo = d["open"], d["low"]
    entry = o.shift(-1)
    ret = o.shift(-(1 + h)) / entry - 1
    mdd = lo[::-1].rolling(h).min()[::-1].shift(-1) / entry - 1
    return pd.DataFrame({"ret": ret, "abs": ret.abs(), "mdd": mdd})


def wilson(k: int, n: int) -> list[float]:
    if n == 0:
        return [float("nan")] * 2
    p, z = k / n, 1.96
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    w = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [c - w, c + w]


def summ(x: pd.Series, kind: str, ci: bool = False) -> dict[str, Any]:
    n = len(x)
    out: dict[str, Any] = {"n": n, "mean": float(x.mean()) if n else None}
    if kind == "ret":
        out["hit"] = float((x > 0).mean()) if n else None
        out["avg_win"] = float(x[x > 0].mean()) if (x > 0).any() else None
        out["avg_loss"] = float(x[x <= 0].mean()) if (x <= 0).any() else None
    if ci and n >= 5:
        b = RNG.choice(x.to_numpy(), (4000, n)).mean(1)
        out["ci_mean"] = [float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))]
        if kind == "ret":
            out["ci_hit"] = wilson(int((x > 0).sum()), n)
    return out


def non_overlap(pos: np.ndarray, gap: int) -> np.ndarray:
    keep, last = [], -10**9
    for p in pos:
        if p - last >= gap:
            keep.append(p)
            last = p
    return np.array(keep, int)


def cell(out: pd.Series, mask: pd.Series, valid: pd.Series, cut: pd.Timestamp, h: int, kind: str = "ret") -> dict[str, Any]:
    """IS and OOS: baseline (all valid days), conditional overlapping, conditional non-overlapping with intervals."""
    res: dict[str, Any] = {}
    for name, sel in (("is", out.index <= cut), ("oos", out.index > cut)):
        v = valid.to_numpy() & out.notna().to_numpy() & sel
        m = mask.to_numpy() & v
        pos = non_overlap(np.flatnonzero(m), h)
        res[name] = {"base": summ(out[v], kind), "cond": summ(out[m], kind), "cond_no": summ(out.iloc[pos], kind, ci=True)}
    res["verdict"] = verdict(res)
    return res


def verdict(r: dict[str, Any]) -> str:
    i, o = r["is"], r["oos"]
    if not i["cond"]["n"] or not o["cond_no"]["n"]:
        return "inconclusive (no signals)"
    d = np.sign(i["cond"]["mean"] - i["base"]["mean"])
    n = o["cond_no"]["n"]
    if n < 15 or "ci_mean" not in o["cond_no"]:
        return f"inconclusive (n={n} small)"

    def side(period: dict[str, Any]) -> int:  # +1 interval above the baseline, -1 below, 0 covers it
        lo, hi = period["cond_no"].get("ci_mean", (-np.inf, np.inf))
        b = period["base"]["mean"]
        return 1 if lo > b else -1 if hi < b else 0

    so, si = side(o), side(i)
    if so == d and si == d and d != 0:
        return "supports"
    if so == d and d != 0:
        return "inconclusive (OOS only: IS interval covers baseline)"
    if so == -d and d != 0:
        return "no edge (OOS reversed)"
    return "no edge" if n >= 30 else f"inconclusive (n={n})"


def episodes(mask: pd.Series, gap: int) -> dict[str, int]:
    m = mask.fillna(False).to_numpy(bool)
    runs = int((m & ~np.r_[False, m[:-1]]).sum())
    return {"days": int(m.sum()), "runs": runs, "independent_at_gap": len(non_overlap(np.flatnonzero(m), gap))}


def split(valid: pd.Series, frac: float = 0.7) -> pd.Timestamp:
    idx = valid[valid].index
    return idx[int(len(idx) * frac) - 1]


def fmt(c: dict[str, Any], kind: str = "ret") -> str:
    i, o = c["is"], c["oos"]

    def one(p: dict[str, Any]) -> str:
        n = p["cond_no"]
        if not n["n"]:
            return "n=0"
        d = (n["mean"] - p["base"]["mean"]) * 100
        h = f" hit {n['hit'] * 100:.0f}% vs {p['base']['hit'] * 100:.0f}%" if kind == "ret" else ""
        return f"n={n['n']:>3} dmean {d:+.2f}pp{h}"

    return f"IS {one(i):<34} OOS {one(o):<34} {c['verdict']}"


# hypotheses ----------------------------------------------------------------------------------------------------------

def run() -> dict[str, Any]:
    res: dict[str, Any] = {"asof": datetime.now(UTC).date().isoformat(), "cells": {}, "headline": [], "history": {},
                           "sanity": {}, "notes": {}}
    cells, head = res["cells"], res["headline"]
    spy, qqq = px("AMEX:SPY"), px("NASDAQ:QQQ")
    res["sanity"]["bars"] = {"SPY": bar_sanity(spy), "QQQ": bar_sanity(qqq)}
    cal = spy.index

    pc = of.put_call_history()
    pc = pc[pc.index < pd.Timestamp(datetime.now(UTC).date())]
    idx = {n: of.cboe_index(n) for n in ("VIX", "VIX3M", "VVIX", "SKEW")}
    res["sanity"]["series"] = {n: series_sanity(s, cal) for n, s in idx.items()}
    res["sanity"]["series"]["put_call"] = series_sanity(pc["total_pc"].dropna(), cal)
    lg, nw = pc[pc.index <= of.LEGACY_END], pc[pc.index > of.LEGACY_END]
    res["sanity"]["pc_splice"] = {
        "legacy_last_year": {k: float(lg.loc["2018-10-05":, k].mean()) for k in ("total_pc", "equity_pc", "index_pc")},
        "daily_first_year": {k: float(nw.iloc[:250][k].mean()) for k in ("total_pc", "equity_pc", "index_pc")},
        "legacy_total_vol_per_day": float((lg.loc["2018-10-05":, "total_call_vol"] + lg.loc["2018-10-05":, "total_put_vol"]).mean()),
        "daily_total_vol_per_day": float((nw.iloc[:250]["total_call_vol"] + nw.iloc[:250]["total_put_vol"]).mean()),
        "oi_first": str(nw["total_oi_pc"].dropna().index[0].date())}

    def on(asset: pd.DataFrame, s: pd.Series) -> pd.Series:
        return s.reindex(asset.index)

    # H1 put/call extremes ---------------------------------------------------------------------------------------------
    feats: dict[str, pd.Series] = {}
    for col in ("equity_pc", "total_pc"):
        feats[f"{col}.raw"] = pc[col].dropna()
        feats[f"{col}.ma5"] = pc[col].dropna().rolling(5).mean()
    for fname, s in feats.items():
        rk = of.trailing_rank(s)
        for an, a in (("SPY", spy), ("QQQ", qqq)):
            r = on(a, rk)
            for h in HORIZONS:
                o = outcomes(a, h)["ret"]
                valid = r.notna() & o.notna()
                cut = split(valid)
                for tail, m in (("top", r >= 0.9), ("bottom", r <= 0.1)):
                    key = f"H1.{fname}.{an}.{tail}.h{h}"
                    cells[key] = cell(o, m, valid, cut, h)
                    if fname == "equity_pc.raw" and h == HEADLINE_H:
                        head.append(key)
            res["history"][f"H1.{fname}"] = {"first": str(rk.dropna().index[0].date()), "n_ranked": int(rk.notna().sum()),
                                            "top": episodes(rk >= 0.9, HEADLINE_H), "bottom": episodes(rk <= 0.1, HEADLINE_H)}
    # volume versus open interest: OI exists only from 2019-10, kept as a count, not tested
    res["notes"]["oi_pc_untested"] = (f"Put/call by open interest exists only from {res['sanity']['pc_splice']['oi_first']}: "
                                      f"{int(nw['equity_oi_pc'].notna().sum())} days, about "
                                      f"{int(nw['equity_oi_pc'].notna().sum() / 10)} independent 10-day windows, too few for an IS/OOS split.")

    # H2 term structure ------------------------------------------------------------------------------------------------
    ratio = of.term_ratio(idx["VIX"], idx["VIX3M"])
    back, contango, flag = ratio > 1, ratio < 1, of.back_in_contango(ratio, 3)
    sets = {"backwardation": back, "contango": contango, "back_in_contango": flag}
    for an, a in (("SPY", spy), ("QQQ", qqq)):
        r = on(a, ratio)
        for h in HORIZONS:
            o = outcomes(a, h)["ret"]
            valid = r.notna() & o.notna()
            cut = split(valid)
            for sn, m in sets.items():
                key = f"H2.{sn}.{an}.h{h}"
                cells[key] = cell(o, on(a, m.astype(float)).fillna(0).astype(bool), valid, cut, h)
                if h == HEADLINE_H:
                    head.append(key)
    res["history"]["H2"] = {"first": str(ratio.index[0].date()), "n": len(ratio),
                            **{k: episodes(v, HEADLINE_H) for k, v in sets.items()}}

    # H3 SKEW, H4 VVIX ---------------------------------------------------------------------------------------------------
    for hn, ser in (("H3.SKEW", idx["SKEW"]), ("H4.VVIX", idx["VVIX"])):
        rk = of.trailing_rank(ser)
        for an, a in (("SPY", spy), ("QQQ", qqq)):
            r = on(a, rk)
            for h in HORIZONS:
                oc = outcomes(a, h)
                for kind in ("ret", "mdd"):
                    o = oc[kind]
                    valid = r.notna() & o.notna()
                    cut = split(valid)
                    for tail, m in (("top", r >= 0.9), ("bottom", r <= 0.1)):
                        key = f"{hn}.{an}.{tail}.h{h}.{kind}"
                        cells[key] = cell(o, m, valid, cut, h, kind)
                        if tail == "top" and h == HEADLINE_H:
                            head.append(key)
        res["history"][hn] = {"first": str(rk.dropna().index[0].date()), "n_ranked": int(rk.notna().sum()),
                              "top": episodes(rk >= 0.9, HEADLINE_H), "bottom": episodes(rk <= 0.1, HEADLINE_H)}

    # H5 crypto: DVOL vs BTC ----------------------------------------------------------------------------------------------
    btc = px("BINANCE:BTCUSDT")
    res["sanity"]["bars"]["BTC"] = bar_sanity(btc)
    dvol = of.deribit_dvol("BTC")
    res["sanity"]["series"]["DVOL"] = series_sanity(dvol, btc.index)
    f5 = {"level": of.trailing_rank(dvol), "chg1d": of.trailing_rank(dvol.pct_change())}
    for fn, rk in f5.items():
        r = on(btc, rk)
        for h in CRYPTO_H:
            oc = outcomes(btc, h)
            for kind in ("ret", "abs"):
                o = oc[kind]
                valid = r.notna() & o.notna()
                cut = split(valid)
                for tail, m in (("top", r >= 0.9), ("bottom", r <= 0.1)):
                    key = f"H5.dvol_{fn}.{tail}.h{h}.{kind}"
                    cells[key] = cell(o, m, valid, cut, h, kind)
                    if tail == "top" and h == 7:
                        head.append(key)
        res["history"][f"H5.dvol_{fn}"] = {"first": str(rk.dropna().index[0].date()), "n_ranked": int(rk.notna().sum()),
                                          "top": episodes(rk >= 0.9, 7), "bottom": episodes(rk <= 0.1, 7)}
    # does DVOL add to plain trailing realised vol for the size of next week's move?
    rv14 = np.log(btc["close"]).diff().rolling(14).std() * np.sqrt(365) * 100
    o7 = outcomes(btc, 7)["abs"]
    frame = pd.DataFrame({"dvol": on(btc, dvol), "rv14": rv14, "fwd_abs7": o7}).dropna()
    cut5 = split(pd.Series(True, frame.index))
    res["H5_vs_realised_vol"] = {p: {"n": len(f), "spearman_dvol": float(f["dvol"].corr(f["fwd_abs7"], method="spearman")),
                                     "spearman_rv14": float(f["rv14"].corr(f["fwd_abs7"], method="spearman"))}
                                 for p, f in (("is", frame[frame.index <= cut5]), ("oos", frame[frame.index > cut5]))}
    res["deribit_book_now"] = of.deribit_book("BTC")

    # H6 filters for long entries --------------------------------------------------------------------------------------
    ranks = {"eq_pc": of.trailing_rank(feats["equity_pc.raw"]), "skew": of.trailing_rank(idx["SKEW"]),
             "vvix": of.trailing_rank(idx["VVIX"]), "ratio": ratio}
    common = pd.concat([v.rename(k) for k, v in ranks.items()], axis=1, sort=True).dropna().index
    h6 = HEADLINE_H
    qvalid = on(qqq, pd.Series(1.0, common)).notna() & outcomes(qqq, h6)["ret"].notna()
    cut6 = split(qvalid)
    res["H6_common_period"] = {"first": str(common[0].date()), "last": str(common[-1].date()), "cut_is_oos": str(cut6.date())}

    def filters(a: pd.DataFrame, vvix_top_favourable: bool) -> dict[str, pd.Series]:
        g = {k: on(a, v) for k, v in ranks.items()}
        vtop = g["vvix"] >= 0.9
        return {"eq_pc_top_decile (fear)": g["eq_pc"] >= 0.9, "contango (VIX<VIX3M)": g["ratio"] < 1,
                "first_contango_after_backwardation": on(a, flag.astype(float)).fillna(0).astype(bool),
                "skew_not_top_decile": g["skew"] < 0.9,
                "vvix_top_decile" if vvix_top_favourable else "vvix_not_top_decile": vtop if vvix_top_favourable else ~vtop}

    # VVIX direction chosen on QQQ in-sample only
    o_q = outcomes(qqq, h6)["ret"]
    v_is = (qvalid & (qqq.index <= cut6)).to_numpy()
    vt = (on(qqq, ranks["vvix"]) >= 0.9).to_numpy() & v_is
    vvix_top = bool(o_q[vt].mean() > o_q[v_is].mean())
    res["notes"]["vvix_filter_direction_chosen_on_IS"] = "top decile favourable" if vvix_top else "NOT top decile favourable"

    h6res: dict[str, Any] = {}
    for sym in ["NASDAQ:QQQ", *BASKET]:
        a = qqq if sym.endswith("QQQ") else px(sym)
        if sym != "NASDAQ:QQQ":
            res["sanity"]["bars"][sym.split(":")[1]] = bar_sanity(a)
        o = outcomes(a, h6)["ret"] - COST
        valid = on(a, pd.Series(1.0, common)).notna() & o.notna()
        for fname, m in filters(a, vvix_top).items():
            m = m.fillna(False).astype(bool)
            h6res[f"{sym.split(':')[1]}.{fname}"] = cell(o, m, valid, cut6, h6)
        h6res[f"{sym.split(':')[1]}.all_days_reference"] = cell(o, valid, valid, cut6, h6)
    cells.update({f"H6.{k}": v for k, v in h6res.items()})
    fnames = list(filters(qqq, vvix_top))
    summary = {}
    for fname in fnames:
        rows = {"is": [], "oos": []}
        for sym in BASKET:
            c = h6res[f"{sym.split(':')[1]}.{fname}"]
            for p in ("is", "oos"):
                n = c[p]["cond_no"]
                if n["n"] >= 5:
                    rows[p].append((n["hit"] - c[p]["base"]["hit"]) * 100)
        summary[fname] = {p: {"stocks": len(v), "median_hit_delta_pp": float(np.median(v)) if v else None,
                              "positive": int(sum(x > 0 for x in v))} for p, v in rows.items()}
    res["H6_basket_summary"] = {"stocks": [s.split(":")[1] for s in BASKET], "by_filter": summary,
                                "note": "Basket = today's large Nasdaq winners (survivorship bias: baselines are inflated). "
                                        "Cost 4 bps round trip (config/markets.yaml us slippage 2 bps per side, fees placeholder 0)."}
    return res


def report(res: dict[str, Any]) -> None:
    cells = res["cells"]
    print("sanity:", json.dumps({k: {kk: (vv if kk in ("n", "first", "last") else {x: y for x, y in vv.items() if x == "total"})
                                      for kk, vv in v.items()} for k, v in res["sanity"]["bars"].items()}))
    print("splice:", json.dumps(res["sanity"]["pc_splice"]))
    for k in res["headline"]:
        kind = "ret" if k.endswith(("ret",)) or ".mdd" not in k and ".abs" not in k else k.rsplit(".", 1)[1]
        print(f"{k:<46} {fmt(cells[k], 'ret' if kind == 'ret' else 'x')}")
    for k in cells:
        if k.startswith("H6.") and (k.startswith("H6.QQQ.")):
            print(f"{k:<62} {fmt(cells[k])}")
    print(json.dumps(res["H6_basket_summary"]["by_filter"], indent=1))
    print(json.dumps(res["history"], indent=0)[:3000])
    from collections import Counter
    print("verdicts over all cells:", dict(Counter(c["verdict"].split(" (")[0] for c in cells.values())), "cells:", len(cells))


if __name__ == "__main__":
    result = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=1, default=float) + "\n")
    report(result)
    print("wrote", OUT)
