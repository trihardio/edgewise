"""Does the stochastic family (Stochastic RSI, Lane's slow stochastic, RSI) predict forward returns? H1-H6.

    PYTHONPATH=src .venv/bin/python scripts/learn_stochastic.py

Data (free): Binance via ccxt (BTC, ETH, SOL on 1h, 4h, 1d from 2021-01-01), Yahoo daily (20 LQ45 names and 20 Nasdaq-100
names from 2018-01-01). End 2026-11-24 (exclusive). Frames are cached under data/cache/learn/stochastic/.
Writes vault/10-Strategies/assets/concepts/learn-stochastic.json and prints compact tables.

Method (fixed before looking at results):
- signal on a closed bar t, entry at the open of bar t+1, forward return = open[t+1+h] / open[t+1] - 1, h = 5, 10, 20 bars.
- chronological split per group (market x timeframe): first 70% of the calendar span is in-sample (IS), the rest
  out-of-sample (OOS). A forward window that crosses the split is dropped from both.
- baseline = every bar of the same group, period and horizon with all indicators valid (regime-matched for H2 and H4).
- event sets are thinned so entries are at least h bars apart per asset (non-overlapping windows).
- CIs: block bootstrap over calendar months (clusters pool the assets, so cross-asset co-movement is respected), 2000
  resamples, seed 7. Verdict (OOS): supports = win-rate difference CI above 0, mean difference above 0 and IS difference
  above 0; no edge = CI covers 0 with half-width <= 5 points (or CI below 0); else inconclusive.
- thresholds: 20 (H1 to H3), 80 (H4), declared in the hypothesis. 10 and 30 are reported as sensitivity only. H6's
  hold N in {5, 10, 20} is chosen on IS expectancy and reported unchanged on OOS.
Survivorship: IDX and Nasdaq names are today's index members (biased upward). Adjusted Yahoo prices.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from edgewise.data.market import DataError, load_ohlcv
from edgewise.ta import library as lib
from edgewise.ta.indicators import atr, rsi, sma

CACHE = ROOT / "data/cache/learn/stochastic"
OUT = ROOT / "vault/10-Strategies/assets/concepts/learn-stochastic.json"
END = "2026-11-24"
HS = (5, 10, 20)
NS = (5, 10, 20)
BOOT = 2000
SEED = 7
CRYPTO = ["BINANCE:BTCUSDT", "BINANCE:ETHUSDT", "BINANCE:SOLUSDT"]
IDX = ["BBCA", "BBRI", "BMRI", "BBNI", "TLKM", "ASII", "UNVR", "ICBP", "INDF", "KLBF", "ADRO", "ANTM", "PTBA", "CPIN",
       "INCO", "MDKA", "ITMG", "UNTR", "PGAS", "EXCL"]
NASDAQ = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "AMD", "AVGO", "NFLX", "COST", "ADBE", "CSCO", "PEP",
          "INTC", "QCOM", "TXN", "AMGN", "HON", "INTU"]
GROUPS = {  # name -> (market, timeframe, symbols, start)
    "crypto-1h": ("crypto", "1h", CRYPTO, "2021-01-01"),
    "crypto-4h": ("crypto", "4h", CRYPTO, "2021-01-01"),
    "crypto-1d": ("crypto", "1d", CRYPTO, "2021-01-01"),
    "idx-1d": ("idx", "1d", [f"IDX:{t}" for t in IDX], "2018-01-01"),
    "nasdaq-1d": ("us", "1d", [f"NASDAQ:{t}" for t in NASDAQ], "2018-01-01"),
}
MKT = yaml.safe_load((ROOT / "config/markets.yaml").read_text())


# ── data ─────────────────────────────────────────────────────


def load(sym: str, tf: str, start: str) -> pd.DataFrame:
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"{sym.replace(':', '-')}_{tf}_{start}_{END}.csv.gz"
    if f.exists():
        return pd.read_csv(f, index_col=0, parse_dates=True)
    for attempt in range(3):
        try:
            df = load_ohlcv(sym, tf, start, END, use_cache=False)
            break
        except Exception:
            if attempt == 2:
                raise
            time.sleep(3)
    df.to_csv(f)
    return df


def sanity(df: pd.DataFrame, tf: str) -> dict:
    flat = (df.open == df.high) & (df.high == df.low) & (df.low == df.close)
    zv = df.volume <= 0
    step = pd.Timedelta({"1h": "1h", "4h": "4h", "1d": "1D"}[tf])
    gaps = int((df.index.to_series().diff() > step * 1.01).sum()) if tf != "1d" else None
    by_year = pd.DataFrame({"n": 1, "flat": flat, "zero_vol": zv}).groupby(df.index.year).sum()
    return {"bars": len(df), "start": str(df.index[0].date()), "end": str(df.index[-1].date()),
            "flat": int(flat.sum()), "zero_vol": int(zv.sum()), "zero_open": int((df.open <= 0).sum()), "gaps": gaps,
            "bad_share": float((flat | zv).mean()), "by_year": by_year.astype(int).to_dict("index")}


def drop_nontrading(df: pd.DataFrame) -> pd.DataFrame:
    """Yahoo fills IDX holidays (New Year, Eid, Good Friday...) with a flat zero-volume copy of the last close. Those are
    not trading days and would feed zero-change bars into RSI, so they are dropped. Flat bars WITH volume are kept."""
    return df[~(((df.open == df.high) & (df.high == df.low) & (df.low == df.close)) & (df.volume <= 0))]


def features(df: pd.DataFrame) -> pd.DataFrame:
    c = df.close
    k, d = lib.stoch_rsi(c)
    sk, sd = lib.stoch(df)
    f = pd.DataFrame({"open": df.open, "high": df.high, "low": df.low, "close": c, "K": k, "D": d, "rsi": rsi(c, 14),
                      "sk": sk, "sd": sd, "wr": lib.williams_r(df), "sma200": sma(c, 200), "atr": atr(df, 14)})
    for h in HS:
        f[f"fwd{h}"] = df.open.shift(-(1 + h)) / df.open.shift(-1) - 1
    return f


def cross_up(a: pd.Series, level: float) -> pd.Series:
    return (a > level) & (a.shift(1) <= level)


def signals(f: pd.DataFrame) -> dict[str, pd.Series]:
    up, dn = f.close > f.sma200, f.close < f.sma200
    k_up = {lv: cross_up(f.K, lv) for lv in (10, 20, 30)}
    s = {f"H1_{lv}": k_up[lv] for lv in (10, 20, 30)}
    s["H2_up"], s["H2_dn"] = k_up[20] & up, k_up[20] & dn
    s["H3"] = (f.sk > f.sd) & (f.sk.shift(1) <= f.sd.shift(1)) & (f.sk < 20)
    s["H4"] = cross_up(f.K, 80) & up
    s["H5_stochrsi"] = f.K < 20
    s["H5_stoch"] = f.sk < 20
    s["H5_rsi"] = f.rsi < 30
    s["H5_rsi_and_stochrsi"] = (f.rsi < 30) & (f.K < 20)
    s["H5_rsi_not_stochrsi"] = (f.rsi < 30) & ~(f.K < 20)
    s["base_all"], s["base_up"], s["base_dn"] = pd.Series(True, f.index), up, dn
    return s


BASELINE = {"H1_10": "base_all", "H1_20": "base_all", "H1_30": "base_all", "H2_up": "base_up", "H2_dn": "base_dn",
            "H3": "base_all", "H4": "base_up", "H5_stochrsi": "base_all", "H5_stoch": "base_all", "H5_rsi": "base_all",
            "H5_rsi_and_stochrsi": "base_all", "H5_rsi_not_stochrsi": "base_all"}


# ── stats ────────────────────────────────────────────────────


def thin(flag: np.ndarray, spacing: int) -> np.ndarray:
    out, last = np.zeros(len(flag), bool), -10**9
    for i in np.flatnonzero(flag):
        if i - last >= spacing:
            out[i], last = True, i
    return out


def event_rows(frames: dict, sigs: dict, name: str, h: int, spacing: int | None) -> pd.DataFrame:
    """Forward returns of one signal (or baseline) across all assets: entry time, exit time, return."""
    parts = []
    for s, f in frames.items():
        ret = f[f"fwd{h}"].to_numpy()
        valid = f[["K", "D", "rsi", "sk", "sd", "sma200", "atr"]].notna().all(axis=1).to_numpy() & ~np.isnan(ret)
        flag = sigs[s][name].fillna(False).to_numpy() & valid
        if spacing:
            flag = thin(flag, spacing)
        i = np.flatnonzero(flag)
        parts.append(pd.DataFrame({"ret": ret[i], "ts": f.index[i + 1], "te": f.index[i + 1 + h]}))
    return pd.concat(parts)


class Cell:
    """Per-month aggregates (n, wins, sum of returns) so the block bootstrap is a matrix lookup."""

    def __init__(self, months: pd.Index, ret: np.ndarray, month_of: np.ndarray):
        self.months = months
        m = pd.Series(month_of).map({k: i for i, k in enumerate(months)}).to_numpy()
        self.n = np.bincount(m, minlength=len(months)).astype(float)
        self.w = np.bincount(m, weights=(ret > 0).astype(float), minlength=len(months))
        self.s = np.bincount(m, weights=ret, minlength=len(months))


def pct(x: np.ndarray, q: float) -> float:
    return float(np.nanpercentile(x, q)) if np.isfinite(x).any() else float("nan")


def compare(x: Cell, y: Cell, rng: np.random.Generator) -> dict:
    nx, ny = x.n.sum(), y.n.sum()
    out = {"n": int(nx), "n_base": int(ny)}
    if nx == 0 or ny == 0:
        return out | {"win": None}
    idx = rng.integers(0, len(x.n), (BOOT, len(x.n)))
    with np.errstate(invalid="ignore", divide="ignore"):
        wx, wy = x.w[idx].sum(1) / x.n[idx].sum(1), y.w[idx].sum(1) / y.n[idx].sum(1)
        mx, my = x.s[idx].sum(1) / x.n[idx].sum(1), y.s[idx].sum(1) / y.n[idx].sum(1)
    out |= {"win": x.w.sum() / nx, "win_base": y.w.sum() / ny, "win_ci": [pct(wx, 2.5), pct(wx, 97.5)],
            "win_diff": x.w.sum() / nx - y.w.sum() / ny, "win_diff_ci": [pct(wx - wy, 2.5), pct(wx - wy, 97.5)],
            "mean": x.s.sum() / nx, "mean_base": y.s.sum() / ny, "mean_diff": x.s.sum() / nx - y.s.sum() / ny,
            "mean_diff_ci": [pct(mx - my, 2.5), pct(mx - my, 97.5)]}
    return out


def verdict(is_c: dict, oos: dict) -> str:
    if oos.get("win") is None or oos["n"] < 30:
        return "inconclusive"
    lo, hi = oos["win_diff_ci"]
    if lo > 0 and oos["mean_diff"] > 0 and is_c.get("win_diff", 0) > 0:
        return "supports"
    if hi < 0 or (lo <= 0 <= hi and (hi - lo) / 2 <= 0.05):
        return "no edge"
    return "inconclusive"


# ── trade rule (H6) ──────────────────────────────────────────


def tick(price: np.ndarray) -> np.ndarray:
    out = np.full(len(price), np.nan)
    prev = -np.inf
    for b in MKT["idx"]["tick_size_bands"]:
        hi = np.inf if b["below"] is None else b["below"]
        out[(price >= prev) & (price < hi)] = b["tick"]
        prev = hi
    return out


def cost_model(market: str, sym: str) -> tuple[float, float, callable]:
    """(buy fee, sell fee, slippage amount per share from the fill price). Fractions."""
    if market == "idx":
        return MKT["idx"]["fees"]["buy_pct"] / 100, MKT["idx"]["fees"]["sell_pct"] / 100, tick
    if market == "us":
        bps = MKT["us"]["slippage_bps"] / 1e4
        return MKT["us"]["fees"]["pct"] / 100, MKT["us"]["fees"]["pct"] / 100, lambda p: p * bps
    bps = MKT["crypto"]["slippage_bps"]["majors" if sym.split(":")[1] in ("BTCUSDT", "ETHUSDT") else "alts"] / 1e4
    fee = MKT["crypto"]["fees"]["spot_taker_pct"] / 100
    return fee, fee, lambda p: p * bps


def simulate(f: pd.DataFrame, n_hold: int, market: str, sym: str, stop_mult: float = 1.5) -> pd.DataFrame:
    """Long on every bar t: entry open[t+1], stop entry - 1.5 ATR(t), exit at close[t+N] or the stop (gap-aware)."""
    o, lo, c, a = (f[k].to_numpy() for k in ("open", "low", "close", "atr"))
    n = len(f)
    t = np.arange(n - n_hold - 1)
    ent, risk = o[t + 1], stop_mult * a[t]
    stop = ent - risk
    ex, hit = np.full(len(t), np.nan), np.zeros(len(t), bool)
    for j in range(1, n_hold + 1):
        bar = t + j
        stopped = ~hit & (lo[bar] <= stop)
        ex[stopped] = np.minimum(o[bar], stop)[stopped] if j > 1 else stop[stopped]
        hit |= stopped
    last = ~hit
    ex[last] = c[t + n_hold][last]
    fb, fs, slip = cost_model(market, sym)
    buy, sell = ent + slip(ent), ex - slip(ex)
    net = sell * (1 - fs) - buy * (1 + fb)
    gross = ex - ent
    res = pd.DataFrame({"R": net / risk, "R_gross": gross / risk, "pct": net / buy, "stopped": hit,
                        "pos": t}, index=f.index[t])
    return res.replace([np.inf, -np.inf], np.nan).dropna()


def trade_stats(r: np.ndarray) -> dict:
    if len(r) == 0:
        return {"n": 0}
    w, l = r[r > 0], r[r <= 0]
    return {"n": len(r), "win": float((r > 0).mean()), "avg_win_R": float(w.mean()) if len(w) else None,
            "avg_loss_R": float(l.mean()) if len(l) else None, "exp_R": float(r.mean())}


# ── main ─────────────────────────────────────────────────────


def main() -> None:
    rng = np.random.default_rng(SEED)
    result: dict = {"meta": {"end": END, "horizons": HS, "holds": NS, "bootstrap": BOOT, "seed": SEED,
                             "generated": time.strftime("%Y-%m-%d"), "script": "scripts/learn_stochastic.py"},
                    "groups": {}}
    for gname, (market, tf, syms, start) in GROUPS.items():
        print(f"\n=== {gname}", flush=True)
        frames, san, excluded = {}, {}, []
        for s in syms:
            try:
                df = load(s, tf, start)
            except DataError as e:  # a delisted or missing name is reported, not hidden
                excluded.append({"symbol": s, "reason": f"load failed: {e}"})
                continue
            san[s] = sanity(df, tf)
            left = sanity(drop_nontrading(df), tf)["bad_share"]  # bad bars that are NOT plain holiday fills
            san[s]["bad_share_after_drop"] = left
            if left > 0.03:
                excluded.append({"symbol": s, "reason": f"flat or zero-volume bars {left:.1%} after dropping holiday fills"})
                continue
            san[s]["dropped_nontrading"] = len(df) - len(drop_nontrading(df))
            frames[s] = features(drop_nontrading(df))
        t0 = min(f.index[0] for f in frames.values())
        t1 = max(f.index[-1] for f in frames.values())
        split = t0 + 0.7 * (t1 - t0)
        g = {"symbols": list(frames), "excluded": excluded, "split": str(split.date()), "span": [str(t0.date()), str(t1.date())],
             "sanity": {s: {k: v for k, v in d.items() if k != "by_year"} for s, d in san.items()},
             "bars_total": int(sum(len(f) for f in frames.values())), "cells": {}, "h5": {}, "h6": {}}
        zero_by_year: dict[int, int] = {}
        for d in san.values():
            for y, v in d["by_year"].items():
                zero_by_year[y] = zero_by_year.get(y, 0) + v["zero_vol"] + v["flat"]
        g["bad_bars_by_year"] = zero_by_year
        sigs = {s: signals(f) for s, f in frames.items()}

        # ---- H1-H5 forward-return cells
        for h in HS:
            data = {name: event_rows(frames, sigs, name, h, None if name.startswith("base") else h)
                    for name in sigs[next(iter(sigs))]}
            for period in ("IS", "OOS"):
                sub = {k: v[v.te < split] if period == "IS" else v[v.ts >= split] for k, v in data.items()}
                months = pd.Index(sorted({m for v in sub.values() for m in v.ts.dt.strftime("%Y-%m")}))
                cells = {k: Cell(months, v.ret.to_numpy(), v.ts.dt.strftime("%Y-%m").to_numpy()) for k, v in sub.items()}
                for name, base in BASELINE.items():
                    g["cells"].setdefault(f"{name}|h{h}", {})[period] = compare(cells[name], cells[base], rng)
                # H5 test: does StochRSI add on top of RSI < 30? (both sets thinned)
                g["h5"].setdefault(f"add_stochrsi_on_rsi|h{h}", {})[period] = compare(
                    cells["H5_rsi_and_stochrsi"], cells["H5_rsi"], rng)
                g["h5"].setdefault(f"rsi_without_stochrsi|h{h}", {})[period] = compare(
                    cells["H5_rsi_not_stochrsi"], cells["H5_rsi"], rng)
        for v in g["cells"].values():
            v["verdict"] = verdict(v["IS"], v["OOS"]) if "OOS" in v and v["OOS"].get("win") is not None else "inconclusive"

        # ---- H5 coincidence and correlation (all valid bars, pooled)
        allf = pd.concat([f.assign(asset=s) for s, f in frames.items()])
        v = allf[["K", "rsi", "sk", "wr", "D", "sd"]].dropna()
        k20, r30, s20 = v.K < 20, v.rsi < 30, v.sk < 20

        def ov(a: pd.Series, b: pd.Series) -> dict:
            both = float((a & b).sum())
            return {"p_b_given_a": both / max(a.sum(), 1), "p_a_given_b": both / max(b.sum(), 1),
                    "jaccard": both / max((a | b).sum(), 1), "lift": both * len(a) / max(a.sum() * b.sum(), 1)}
        g["h5"]["base_rates"] = {"stochrsi_lt20": float(k20.mean()), "rsi_lt30": float(r30.mean()), "stoch_lt20": float(s20.mean())}
        g["h5"]["overlap_stochrsi_vs_rsi"] = ov(k20, r30)
        g["h5"]["overlap_stochrsi_vs_stoch"] = ov(k20, s20)
        g["h5"]["overlap_rsi_vs_stoch"] = ov(r30, s20)
        g["h5"]["corr"] = v[["K", "rsi", "sk", "wr"]].corr().round(3).to_dict()
        # H5 extra: share of the stoch_rsi < 20 bars that fall in each regime (how often it is just a dip)
        g["h5"]["stochrsi_lt20_in_uptrend"] = float(((allf.K < 20) & (allf.close > allf.sma200))[allf.K.notna() & allf.sma200.notna()].mean())

        # ---- H6 trade rule
        market_name = market
        for n_hold in NS:
            per = {"IS": [], "OOS": []}
            base = {"IS": [], "OOS": []}
            for s, f in frames.items():
                sim = simulate(f, n_hold, market_name, s)
                sg = sigs[s]["H2_up"].reindex(sim.index).fillna(False).to_numpy()
                valid = f[["K", "sma200", "atr"]].notna().all(axis=1).reindex(sim.index).to_numpy()
                up = sigs[s]["base_up"].reindex(sim.index).fillna(False).to_numpy() & valid
                flag = thin(sg & valid, n_hold)
                te_idx = f.index[np.minimum(sim.pos.to_numpy() + 1 + n_hold, len(f) - 1)]
                ts_idx = f.index[sim.pos.to_numpy() + 1]
                for name, m_ in (("sig", flag), ("base", up)):
                    d = sim[m_].assign(ts=ts_idx[m_], te=te_idx[m_])
                    (per if name == "sig" else base)["IS"].append(d[d.te < split])
                    (per if name == "sig" else base)["OOS"].append(d[d.ts >= split])
            row = {}
            for period in ("IS", "OOS"):
                sg_d, bs_d = pd.concat(per[period]), pd.concat(base[period])
                months = pd.Index(sorted(set(sg_d.ts.dt.strftime("%Y-%m")) | set(bs_d.ts.dt.strftime("%Y-%m"))))
                cs = Cell(months, sg_d.R.to_numpy(), sg_d.ts.dt.strftime("%Y-%m").to_numpy())
                cb = Cell(months, bs_d.R.to_numpy(), bs_d.ts.dt.strftime("%Y-%m").to_numpy())
                cmp = compare(cs, cb, rng)  # mean = expectancy in R; win = share of net-positive trades
                st = trade_stats(sg_d.R.to_numpy())
                row[period] = {"signal": st | {"exp_R_gross": float(sg_d.R_gross.mean()) if len(sg_d) else None,
                                              "mean_net_pct": float(sg_d.pct.mean()) if len(sg_d) else None,
                                              "stopped_share": float(sg_d.stopped.mean()) if len(sg_d) else None,
                                              "exp_R_ci": [cmp["mean_diff_ci"][0] + cmp["mean_base"], cmp["mean_diff_ci"][1] + cmp["mean_base"]] if "win" in cmp and cmp["win"] is not None else None},
                               "baseline_uptrend": trade_stats(bs_d.R.to_numpy()) | {"mean_net_pct": float(bs_d.pct.mean()) if len(bs_d) else None},
                               "exp_R_diff": cmp.get("mean_diff"), "exp_R_diff_ci": cmp.get("mean_diff_ci")}
            g["h6"][f"N{n_hold}"] = row
        best = max(NS, key=lambda n: g["h6"][f"N{n}"]["IS"]["signal"].get("exp_R", -9) if g["h6"][f"N{n}"]["IS"]["signal"]["n"] else -9)
        g["h6"]["best_N_on_IS"] = best
        result["groups"][gname] = g
        _print_group(gname, g)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=1, default=lambda o: None if o is None else float(o)))
    print(f"\nwrote {OUT.relative_to(ROOT)}")


def _fmt(c: dict) -> str:
    if not c or c.get("win") is None:
        return f"n={c.get('n', 0):>5}  -"
    lo, hi = c["win_diff_ci"]
    return (f"n={c['n']:>5} win {c['win']*100:4.1f}% vs {c['win_base']*100:4.1f}% d={c['win_diff']*100:+5.1f} "
            f"[{lo*100:+5.1f},{hi*100:+5.1f}] mean {c['mean']*100:+5.2f}% vs {c['mean_base']*100:+5.2f}%")


def _print_group(name: str, g: dict) -> None:
    print(f"split {g['split']}  assets {len(g['symbols'])}  excluded {[e['symbol'] for e in g['excluded']]}")
    for key in ("H1_20|h10", "H2_up|h10", "H2_dn|h10", "H3|h10", "H4|h10"):
        v = g["cells"][key]
        print(f"{key:<10} IS  {_fmt(v['IS'])}\n{'':<10} OOS {_fmt(v['OOS'])}  -> {v['verdict']}")
    for key, v in g["h5"].items():
        if "|h10" in key:
            print(f"{key:<28} IS  {_fmt(v['IS'])}\n{'':<28} OOS {_fmt(v['OOS'])}")
    print("overlap stochrsi/rsi", {k: round(x, 3) for k, x in g["h5"]["overlap_stochrsi_vs_rsi"].items()},
          "| stochrsi/stoch", {k: round(x, 3) for k, x in g["h5"]["overlap_stochrsi_vs_stoch"].items()})
    for n in NS:
        r = g["h6"][f"N{n}"]
        for p in ("IS", "OOS"):
            s, b = r[p]["signal"], r[p]["baseline_uptrend"]
            if s["n"]:
                print(f"H6 N={n:>2} {p:<3} n={s['n']:>5} win {s['win']*100:4.1f}% avgW {s['avg_win_R'] or 0:+.2f}R avgL {s['avg_loss_R'] or 0:+.2f}R "
                      f"exp {s['exp_R']:+.3f}R (gross {s['exp_R_gross']:+.3f}) net {s['mean_net_pct']*100:+.2f}%  | uptrend base exp {b.get('exp_R', float('nan')):+.3f}R n={b['n']}")
    print("H6 best N on IS:", g["h6"]["best_N_on_IS"])


if __name__ == "__main__":
    main()
