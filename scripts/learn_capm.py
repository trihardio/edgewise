"""Does CAPM beta, alpha, momentum or residual volatility predict the next month (or week)? `learn` track `capm`.

    PYTHONPATH=src .venv/bin/python scripts/learn_capm.py            # fetch (cached), measure, write the JSON
    PYTHONPATH=src .venv/bin/python scripts/learn_capm.py --fetch    # only download and run the bar-sanity counts

Free data only: Yahoo (yfinance, split- and dividend-adjusted) for IDX and US stocks, Binance (ccxt via
edgewise.data.market.load_ohlcv) for crypto. Every download is cached under data/cache/learn/capm/ (git-ignored).
Writes vault/10-Strategies/assets/concepts/learn-capm.json.

Method (fixed before looking at any result):
  decision at the close of the last trading day of each month (Sunday for crypto weeks); every feature uses bars up
  to and including that close; entry is the NEXT bar's open; the forward return runs open to open to the next
  decision's next open. First 70% of decision dates are in-sample (IS), the last 30% out-of-sample (OOS).
  No threshold is tuned: quintiles are cross-sectional ranks, alpha > 0 is the CAPM line itself.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from edgewise.quant import capm

CACHE = ROOT / "data" / "cache" / "learn" / "capm"
OUT = ROOT / "vault" / "10-Strategies" / "assets" / "concepts" / "learn-capm.json"
STOCK_START, CRYPTO_START = "2014-01-01", "2020-01-01"  # a year earlier than the first signal, which needs 252 returns
CRYPTO = ["ETH", "BNB", "XRP", "ADA", "SOL", "DOGE", "LTC", "LINK", "DOT", "TRX", "AVAX", "ATOM", "UNI", "XLM", "ETC",
          "BCH", "FIL", "NEAR", "AAVE", "ALGO"]
UNIVERSES = {  # name -> (list file, Yahoo suffix, benchmark Yahoo symbol, benchmark note)
    "idx": ("lq45.csv", ".JK", "^JKSE", "Jakarta Composite (price index, no dividends)"),
    "ndx": ("ndx100.csv", "", "QQQ", "QQQ (adjusted: includes dividends)"),
}


def read_list(name: str) -> list[str]:
    df = pd.read_csv(ROOT / "config" / "universe" / name, comment="#")
    syms = [s.strip() for s in df["symbol"]]
    return [s for s in syms if s != "GOOG"]  # two share classes would count one company twice


def _cache_path(key: str) -> Path:
    return CACHE / (key.replace("^", "_").replace(":", "-").replace("/", "") + ".csv")


def _tidy(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns=str.lower)[["open", "high", "low", "close", "volume"]].astype(float)
    idx = pd.DatetimeIndex(df.index)
    df.index = (idx.tz_localize(None) if idx.tz is not None else idx).normalize()  # the exchange's own calendar date
    return df[~df.index.duplicated(keep="last")].sort_index().dropna(subset=["close"])


def fetch_yahoo(sym: str, refresh: bool = False) -> pd.DataFrame | None:
    p = _cache_path("Y-" + sym)
    if p.exists() and not refresh:
        return pd.read_csv(p, index_col=0, parse_dates=True)
    import yfinance as yf

    for attempt in range(4):  # Yahoo's first call after a pause often fails: retry before giving up
        try:
            h = yf.Ticker(sym).history(start=STOCK_START, auto_adjust=True)
            if len(h):
                df = _tidy(h)
                CACHE.mkdir(parents=True, exist_ok=True)
                df.to_csv(p)
                return df
        except Exception:  # noqa: BLE001, S110 - retried below
            pass
        time.sleep(2 + 3 * attempt)
    return None


def fetch_binance(base: str, refresh: bool = False) -> pd.DataFrame | None:
    p = _cache_path(f"B-{base}")
    if p.exists() and not refresh:
        return pd.read_csv(p, index_col=0, parse_dates=True)
    from edgewise.data.market import load_ohlcv

    for attempt in range(3):
        try:
            df = load_ohlcv(f"BINANCE:{base}USDT", "1d", start=CRYPTO_START, use_cache=False)
            df.index = df.index.tz_localize(None).normalize()
            CACHE.mkdir(parents=True, exist_ok=True)
            df.to_csv(p)
            return df
        except Exception:  # noqa: BLE001 - retried below
            time.sleep(3 + 3 * attempt)
    return None


def fetch_all(refresh: bool = False) -> dict[str, dict[str, pd.DataFrame]]:
    data: dict[str, dict[str, pd.DataFrame]] = {}
    for u, (file, suffix, bench, _) in UNIVERSES.items():
        syms = [s.replace(".", "-") + suffix for s in read_list(file)] + [bench]
        with ThreadPoolExecutor(4) as ex:
            got = list(ex.map(lambda s: fetch_yahoo(s, refresh), syms))
        data[u] = {s: d for s, d in zip(syms, got, strict=True) if d is not None}
        miss = [s for s, d in zip(syms, got, strict=True) if d is None]
        print(f"{u}: {len(data[u])}/{len(syms)} loaded" + (f"; missing {miss}" if miss else ""))
    syms = CRYPTO + ["BTC"]
    with ThreadPoolExecutor(4) as ex:
        got = list(ex.map(lambda s: fetch_binance(s, refresh), syms))
    data["crypto"] = {s: d for s, d in zip(syms, got, strict=True) if d is not None}
    miss = [s for s, d in zip(syms, got, strict=True) if d is None]
    print(f"crypto: {len(data['crypto'])}/{len(syms)} loaded" + (f"; missing {miss}" if miss else ""))
    return data


def bar_sanity(frames: dict[str, pd.DataFrame]) -> dict[str, dict[str, float]]:
    """Share of bars by year that have zero volume, are flat (open = high = low = close) or carry a zero field."""
    rows = []
    for df in frames.values():
        d = pd.DataFrame({"zero_vol": df["volume"] <= 0, "flat": (df["high"] == df["low"]) & (df["open"] == df["close"]),
                          "zero_field": (df[["open", "high", "low", "close"]] <= 0).any(axis=1), "year": df.index.year})
        rows.append(d)
    allb = pd.concat(rows)
    g = allb.groupby("year")
    out = {str(y): {"bars": len(x), "zero_volume_pct": round(100 * float(x["zero_vol"].mean()), 2),
                    "flat_pct": round(100 * float(x["flat"].mean()), 2),
                    "zero_field_pct": round(100 * float(x["zero_field"].mean()), 3)} for y, x in g}
    return out

# ── panel and features ──────────────────────────────────────────────────────────────────────────────────────────
MIN_NAMES = {"idx": 15, "ndx": 20, "crypto": 10}  # a quintile of fewer than 3 names is noise
BOOT, SEED, IS_SHARE = 4000, 20261125, 0.70


# IDX only: a one-day move beyond 50% is read as a data error. Checked on 2026-11-25: the only such moves in LQ45 are
# six MAPI flips between -90% and +900% in May 2018 (an unadjusted split). The five in the Nasdaq-100 list (ALNY, AMD,
# MRNA, PDD, SHOP) are real earnings moves and stay in.
JUMP = 0.5


def build(frames: dict[str, pd.DataFrame], bench: str, kind: str, window: int, periods: int, dropzv: bool,
          jump: float | None = None) -> dict:
    """Features at each decision date (rows) for every stock (columns), plus open-to-open forward returns.

    kind "M": decision on the last trading day of each month; "W": on each Sunday (crypto trades every day).
    A stock bar with zero volume is treated as no trade (set missing): Yahoo fills IDX days nobody traded with
    the last price, and an open that did not trade cannot be bought at. With `jump`, any stock-period whose feature
    window or forward window holds a one-day move beyond `jump` is dropped (counted in d["jump_dropped"])."""
    b = frames[bench]
    cal = b.index
    names = [k for k in frames if k != bench]
    clean = {k: (frames[k][frames[k]["volume"] > 0] if dropzv else frames[k]) for k in names}
    C = pd.DataFrame({k: clean[k]["close"] for k in names}).reindex(cal)
    O = pd.DataFrame({k: clean[k]["open"] for k in names}).reindex(cal)
    cols = {f: {} for f in ("beta", "alpha", "resid_vol")}
    for k in names:
        r = capm.rolling_capm(C[k].dropna(), b["close"], window, 0.0, periods)
        for f, store in cols.items():
            store[k] = r[f]
    F = {f: pd.DataFrame(v).reindex(index=cal, columns=names) for f, v in cols.items()}
    Cf = C.ffill(limit=5)
    F["mom"] = Cf.shift(21) / Cf.shift(252) - 1  # 12-1: from t-252 to t-21, skipping the last month
    pos = (np.where(cal.dayofweek == 6)[0] if kind == "W"
           else pd.Series(np.arange(len(cal)), index=cal).groupby(cal.to_period("M")).last().to_numpy())

    def open_at(p: np.ndarray, frame: pd.DataFrame | pd.Series) -> np.ndarray:
        a = frame.to_numpy(float)
        out = np.full((len(p),) + a.shape[1:], np.nan)
        ok = p < len(a)
        out[ok] = a[p[ok]]
        return out

    ent, bo = open_at(pos + 1, O), open_at(pos + 1, b["open"])
    def fwd(k: int, arr: np.ndarray) -> np.ndarray:
        out = np.full_like(arr, np.nan)
        out[: len(pos) - k] = arr[k:] / arr[: len(pos) - k] - 1
        return out

    d = {"dates": cal[pos], "names": names, "bar": C.iloc[pos].notna().to_numpy(), "ppy": 52 if kind == "W" else 12,
         "fwd1": fwd(1, ent), "fwd3": fwd(3, ent), "bfwd1": fwd(1, bo), "bfwd3": fwd(3, bo), "jump_dropped": 0}
    for f in F:
        d[f] = F[f].iloc[pos].to_numpy(float, copy=True)
    if jump:
        J = pd.DataFrame({k: clean[k]["close"].pct_change().abs() > jump for k in names}).reindex(cal)
        J = J.fillna(False).astype(int).cumsum().to_numpy()
        before = np.isfinite(d["fwd1"])
        back = J[pos] - J[np.maximum(pos - 252, 0)] > 0  # a jump inside the 252-day feature window
        for f in ("beta", "alpha", "resid_vol", "mom"):
            d[f][back] = np.nan
        for k, key in ((1, "fwd1"), (3, "fwd3")):
            exit_ = np.minimum(np.r_[pos[k:] + 1, [len(cal) - 1] * k], len(cal) - 1)
            d[key][J[exit_] - J[pos] > 0] = np.nan  # a jump between the entry bar and the exit bar
        d["jump_dropped"] = int((before & ~np.isfinite(d["fwd1"]) | before & back).sum())
    return d


def block_idx(T: int, L: int, B: int, rng: np.random.Generator) -> np.ndarray:
    """Circular moving-block bootstrap indices (B x T). L=1 is the plain bootstrap; months that overlap get L=3."""
    n_blocks = -(-T // L)
    starts = rng.integers(0, T, (B, n_blocks))
    return ((starts[:, :, None] + np.arange(L)) % T).reshape(B, -1)[:, :T]


def groups(sig: np.ndarray, fwd: np.ndarray, mask: np.ndarray, rows: np.ndarray, k: int) -> dict[str, np.ndarray]:
    """Per decision date: mean forward return, positive count and size of each group, and the whole universe's.
    k=5: quintiles of `sig` ranked within the date (group 0 lowest). k=2: group 1 is sig > 0, group 0 the rest."""
    G, H, N = (np.full((len(rows), k), np.nan), np.zeros((len(rows), k)), np.zeros((len(rows), k)))
    A, HA, NA = np.full(len(rows), np.nan), np.zeros(len(rows)), np.zeros(len(rows))
    for j, t in enumerate(rows):
        m = mask[t]
        v, f = sig[t][m], fwd[t][m]
        g = (np.argsort(np.argsort(v, kind="stable"), kind="stable") * k) // len(v) if k == 5 else (v > 0).astype(int)
        for q in range(k):
            sel = g == q
            N[j, q] = sel.sum()
            if sel.any():
                G[j, q], H[j, q] = f[sel].mean(), (f[sel] > 0).sum()
        A[j], HA[j], NA[j] = f.mean(), (f > 0).sum(), len(f)
    keep = np.isfinite(G).all(1)
    return {key: v[keep] for key, v in {"G": G, "H": H, "N": N, "A": A, "HA": HA, "NA": NA}.items()} | {"rows": rows[keep]}


def pct(x: np.ndarray, q: tuple[float, float] = (2.5, 97.5)) -> list[float]:
    return [round(float(v), 3) for v in np.percentile(x, q)]


def sharpe(G: np.ndarray, ppy: int) -> np.ndarray:
    return G.mean(-2) / G.std(-2, ddof=1) * np.sqrt(ppy)


def summarize(g: dict[str, np.ndarray], lo: int, hi: int, ppy: int, rng: np.random.Generator, L: int = 1,
              bench: np.ndarray | None = None) -> dict:
    """Group table, spread (hi minus lo) with a bootstrap interval over decision dates, hit rates against the
    universe's own hit rate, and for beta sorts the benchmark alpha of each end."""
    G, H, N, A, HA, NA = (g[k] for k in ("G", "H", "N", "A", "HA", "NA"))
    T = len(G)
    if T < 12:
        return {"months": T, "note": "fewer than 12 decision dates"}
    idx = block_idx(T, L, BOOT, rng)
    spread = G[:, hi] - G[:, lo]
    boot_spread = spread[idx].mean(1) * 100
    base_hit = HA.sum() / NA.sum()
    hit_ci = {}
    for q in (lo, hi):
        d = H[idx][:, :, q].sum(1) / N[idx][:, :, q].sum(1) - HA[idx].sum(1) / NA[idx].sum(1)
        hit_ci[str(q)] = pct(d * 100)
    sh = sharpe(G, ppy)
    out = {
        "decision_dates": T, "stock_periods": int(NA.sum()), "mean_names": round(float(NA.mean()), 1),
        "group_mean_pct": [round(float(v) * 100, 3) for v in G.mean(0)],
        "group_sharpe": [round(float(v), 3) for v in sh],
        "group_hit_portfolio": [round(float(v), 3) for v in (G > 0).mean(0)],
        "group_hit_stock": [round(float(v), 4) for v in H.sum(0) / N.sum(0)],
        "baseline": {"mean_pct": round(float(A.mean()) * 100, 3), "sharpe": round(float(sharpe(A[:, None], ppy)[0]), 3),
                     "hit_portfolio": round(float((A > 0).mean()), 3), "hit_stock": round(float(base_hit), 4)},
        "spread_pct": round(float(spread.mean()) * 100, 3), "spread_ci95": pct(boot_spread),
        "spread_t": round(float(spread.mean() / (spread.std(ddof=1) / np.sqrt(T))), 2),
        "hit_minus_baseline_ci95_pp": hit_ci,
        "sharpe_lo_minus_hi": round(float(sh[lo] - sh[hi]), 3),
        "sharpe_lo_minus_hi_ci95": pct(sharpe(G[idx][:, :, lo, None], ppy)[:, 0] - sharpe(G[idx][:, :, hi, None], ppy)[:, 0]),
    }
    if bench is not None and len(bench) == T:
        def alpha(x: np.ndarray, b: np.ndarray) -> np.ndarray:  # monthly alpha of a group on the benchmark
            xm, bm = x.mean(-1), b.mean(-1)
            slope = ((x - xm[..., None]) * (b - bm[..., None])).mean(-1) / ((b - bm[..., None]) ** 2).mean(-1)
            return xm - slope * bm
        d0 = alpha(G[:, lo], bench) - alpha(G[:, hi], bench)
        db = alpha(G[:, lo][idx], bench[idx]) - alpha(G[:, hi][idx], bench[idx])
        out["alpha_lo_minus_hi_pct_per_period"] = round(float(d0) * 100, 3)
        out["alpha_lo_minus_hi_ci95"] = pct(db * 100)
    return out


def ci_mean(x: np.ndarray, rng: np.random.Generator, L: int = 1) -> dict:
    x = x[np.isfinite(x)]
    if len(x) < 12:
        return {"n": len(x), "note": "fewer than 12"}
    b = x[block_idx(len(x), L, BOOT, rng)].mean(1) * 100
    return {"n": len(x), "mean_pct": round(float(x.mean()) * 100, 3), "ci95": pct(b),
            "t": round(float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))), 2)}


def verdict(ci: list[float], sign: int) -> str:
    """OOS spread against the sign the literature predicts: supports, contradicts, or inconclusive (CI covers 0)."""
    if ci[0] > 0 or ci[1] < 0:
        return "supports" if (ci[0] > 0) == (sign > 0) else "contradicts"
    return "inconclusive"


def split_rows(d: dict, mask: np.ndarray, n_min: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    rows = np.where(mask.sum(1) >= n_min)[0]
    cut = d["dates"][rows[round(IS_SHARE * len(rows))]]
    return rows, rows[d["dates"][rows] < cut], rows[d["dates"][rows] >= cut]


def fm_slopes(sig: np.ndarray, fwd: np.ndarray, mask: np.ndarray, rows: np.ndarray) -> np.ndarray:
    return np.array([np.polyfit(sig[t][mask[t]], fwd[t][mask[t]], 1)[0] for t in rows])


def stocks(name: str, d: dict, rng: np.random.Generator) -> dict:
    fin = np.isfinite
    base = d["bar"] & fin(d["beta"]) & fin(d["alpha"]) & fin(d["resid_vol"]) & fin(d["mom"])
    m1, m3 = base & fin(d["fwd1"]), base & fin(d["fwd3"]) & fin(d["fwd1"])
    rows, is1, oos1 = split_rows(d, m1, MIN_NAMES[name])
    out: dict = {"first_decision": str(d["dates"][rows[0]].date()), "last_decision": str(d["dates"][rows[-1]].date()),
                 "is_until": str(d["dates"][is1[-1]].date()), "stock_months": int(m1[rows].sum()),
                 "names": len(d["names"]), "H": {},
                 "extremes_fwd1_pct": [round(float(d["fwd1"][m1].min()) * 100, 1), round(float(d["fwd1"][m1].max()) * 100, 1)]}
    ppy = d["ppy"]
    cut = d["dates"][oos1[0]]

    def periods(rowset: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        return rowset[d["dates"][rowset] < cut], rowset[d["dates"][rowset] >= cut]

    sorts = {"H1_beta_quintiles": ("beta", 0, 4, +1), "H2_beta_low_vs_high": ("beta", 0, 4, -1),
             "H4_momentum_12_1": ("mom", 0, 4, +1), "H5_resid_vol": ("resid_vol", 0, 4, -1)}
    for key, (sig, lo, hi, sign) in sorts.items():
        res = {}
        for label, rs in (("IS", is1), ("OOS", oos1)):
            g = groups(d[sig], d["fwd1"], m1, rs, 5)
            res[label] = summarize(g, lo, hi, ppy, rng, 1, d["bfwd1"][g["rows"]] if key.startswith("H2") else None)
        # H2 reads the Sharpe difference (low minus high) as its sign; the others read the return spread (high minus low)
        res["predicted_sign"] = sign
        if key.startswith("H2"):
            res["verdict_oos"] = verdict(res["OOS"].get("sharpe_lo_minus_hi_ci95", [0, 0]), 1)
        else:
            res["verdict_oos"] = verdict(res["OOS"].get("spread_ci95", [0, 0]), sign)
        out["H"][key] = res
    # H1 also as a Fama-MacBeth slope: next-month return on beta, against the market's own realised return
    fm = {}
    for label, rs in (("IS", is1), ("OOS", oos1)):
        s = fm_slopes(d["beta"], d["fwd1"], m1, rs)
        mk = d["bfwd1"][rs]
        fm[label] = {"slope": ci_mean(s, rng), "market_return": ci_mean(mk, rng), "slope_minus_market": ci_mean(s - mk, rng)}
    out["H"]["H1_beta_quintiles"]["fama_macbeth"] = fm
    # H3: positive trailing-252-day Jensen alpha against the rest, 1 and 3 months ahead
    h3 = {}
    for hz, fk, mk_, L in ((1, "fwd1", m1, 1), (3, "fwd3", m3, 3)):
        rows_h, a, b = split_rows(d, mk_, MIN_NAMES[name])
        a, b = periods(rows_h)
        for label, rs in (("IS", a), ("OOS", b)):
            g = groups(d["alpha"], d[fk], mk_, rs, 2)
            h3.setdefault(f"{hz}m", {})[label] = summarize(g, 0, 1, 12 / hz, rng, L)
            s = h3[f"{hz}m"][label]
            if "spread_ci95" in s:
                s["share_positive_alpha"] = round(float(g["N"][:, 1].sum() / g["N"].sum()), 3)
        h3[f"{hz}m"]["verdict_oos"] = verdict(h3[f"{hz}m"]["OOS"].get("spread_ci95", [0, 0]), +1)
    out["H"]["H3_alpha_persistence"] = h3
    return out


def crypto(d: dict, rng: np.random.Generator) -> dict:
    """H6: does the beta to BTC predict an alt's next-week return, in BTC-up and BTC-down weeks separately?
    Splitting weeks by BTC's own next-week sign uses the future: a diagnostic of what beta is, not a tradable rule."""
    fin = np.isfinite
    m = d["bar"] & fin(d["beta"]) & fin(d["fwd1"])
    rows, is1, oos1 = split_rows(d, m, MIN_NAMES["crypto"])
    out = {"first_decision": str(d["dates"][rows[0]].date()), "last_decision": str(d["dates"][rows[-1]].date()),
           "is_until": str(d["dates"][is1[-1]].date()), "alt_weeks": int(m[rows].sum()), "alts": len(d["names"]), "H6": {}}
    resid = d["fwd1"] - d["beta"] * d["bfwd1"][:, None]  # what is left of the week after beta x BTC
    for label, rs in (("IS", is1), ("OOS", oos1)):
        res = {}
        for tag, sel in (("all", rs), ("btc_up", rs[d["bfwd1"][rs] > 0]), ("btc_down", rs[d["bfwd1"][rs] <= 0])):
            g = groups(d["beta"], d["fwd1"], m, sel, 5)
            gr = groups(d["beta"], resid, m & fin(resid), sel, 5)
            slopes = fm_slopes(d["beta"], d["fwd1"], m, sel)
            res[tag] = {"weeks": len(sel), "btc_mean_return_pct": round(float(d["bfwd1"][sel].mean()) * 100, 3),
                        "fm_slope": ci_mean(slopes, rng),
                        "fm_slope_minus_btc_return": ci_mean(slopes - d["bfwd1"][sel], rng),
                        "q5_minus_q1_return": ci_mean(g["G"][:, 4] - g["G"][:, 0], rng),
                        "q5_minus_q1_after_beta_x_btc_removed": ci_mean(gr["G"][:, 4] - gr["G"][:, 0], rng),
                        "alt_mean_pct": [round(float(v) * 100, 3) for v in g["G"].mean(0)],
                        "alt_hit_stock": [round(float(v), 3) for v in g["H"].sum(0) / g["N"].sum(0)],
                        "baseline_hit_stock": round(float(g["HA"].sum() / g["NA"].sum()), 3)}
        out["H6"][label] = res
    return out


def measure(data: dict) -> dict:
    rng = np.random.default_rng(SEED)
    out: dict = {}
    for u, (_, _, bench, note) in UNIVERSES.items():
        d = build(data[u], bench, "M", 252, 252, True, JUMP if u == "idx" else None)
        out[u] = stocks(u, d, rng) | {"benchmark": bench, "benchmark_note": note}
        out[u]["jump_dropped_stock_months"] = d["jump_dropped"]
    d = build(data["crypto"], "BTC", "W", 180, 365, False)
    out["crypto"] = crypto(d, rng) | {"benchmark": "BTC", "beta_window_days": 180}
    return out


def table(res: dict) -> None:
    for u in ("idx", "ndx"):
        r = res[u]
        print(f"\n== {u} ({r['names']} names, {r['first_decision']} to {r['last_decision']}, IS until {r['is_until']}, "
              f"{r['stock_months']} stock-months; fwd1 extremes {r['extremes_fwd1_pct']}%)")
        for k, v in r["H"].items():
            if k.startswith("H3"):
                for hz, x in v.items():
                    for lab in ("IS", "OOS"):
                        s = x[lab]
                        print(f"  H3 {hz} {lab}: A-rest {s.get('spread_pct')}% CI {s.get('spread_ci95')} n={s.get('decision_dates')}")
                    print(f"     verdict {x['verdict_oos']}")
                continue
            for lab in ("IS", "OOS"):
                s = v[lab]
                print(f"  {k} {lab}: spread {s.get('spread_pct')}% CI {s.get('spread_ci95')} t={s.get('spread_t')} "
                      f"q={s.get('group_mean_pct')} sharpe={s.get('group_sharpe')} n={s.get('decision_dates')}")
            print(f"     verdict {v['verdict_oos']}")
    c = res["crypto"]
    print(f"\n== crypto ({c['alts']} alts, {c['first_decision']} to {c['last_decision']}, IS until {c['is_until']})")
    for lab in ("IS", "OOS"):
        for tag, x in c["H6"][lab].items():
            print(f"  H6 {lab} {tag}: weeks={x['weeks']} btc={x['btc_mean_return_pct']}% fm_slope={x['fm_slope'].get('mean_pct')} "
                  f"Q5-Q1={x['q5_minus_q1_return'].get('mean_pct')} CI {x['q5_minus_q1_return'].get('ci95')} "
                  f"after-beta={x['q5_minus_q1_after_beta_x_btc_removed'].get('mean_pct')}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true", help="download and print bar sanity only")
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    data = fetch_all(args.refresh)
    sanity = {u: bar_sanity({k: x for k, x in fr.items() if k not in ("^JKSE", "QQQ", "BTC")}) for u, fr in data.items()}
    if args.fetch:
        for u, v in sanity.items():
            print(f"\nbar sanity, {u}")
            for y, row in v.items():
                print(f"  {y}: {row}")
        sys.exit(0)
    res = measure(data)
    res["meta"] = {
        "date": "2026-11-25", "script": "scripts/learn_capm.py", "seed": SEED, "bootstrap": BOOT, "is_share": IS_SHARE,
        "bar_sanity_by_year": sanity,
        "universes": {"idx": "LQ45 list in config/universe/lq45.csv (fetched 2026-11-23), Yahoo .JK daily adjusted",
                      "ndx": "Nasdaq-100 list in config/universe/ndx100.csv (fetched 2026-11-24), GOOG dropped, Yahoo daily adjusted",
                      "crypto": "20 large Binance USDT alts picked by hand on 2026-11-25: " + ", ".join(CRYPTO)},
        "survivorship": "every list is today's: stocks that fell out of the index, were delisted or went to zero are "
                        "missing, and crypto picks are coins that survived to 2026. This lifts every average return.",
        "rf": 0.0, "costs": "not applied: these are rank tests, not trade rules. IDX round trip is 0.15% + 0.25% = 0.40% "
                            "plus one tick (config/markets.yaml); a long leg that is fully replaced each month pays it each month.",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8")
    table(res)
    print(f"\nwrote {OUT.relative_to(ROOT)}")
