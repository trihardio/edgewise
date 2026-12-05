"""Round 7 RELATIVE search: per-listing feature panel, cut at 2024-07-01 (holdout guard in lib.py).

One row per daily bar of every listing (segment) of every coin that was ever in the point-in-time top 250 (spot volume)
or had a perp, before 2024-07. Own-coin features come from the app's DSL evaluator (so each indicator is the DSL's);
relative features come from wide (date x listing) close matrices, one column per listing, so no window ever crosses a
relisting. Reference legs: BTC, ETH, and an equal-weight basket of the point-in-time top-20 / top-40 of the day's month
excluding the coin itself. A partner's bar is always the one with the SAME date (same close stamp).

Feature naming (all use bars closed at the row's date; entry is the next open):
  z{ref}{n}   zscore(ratio, n)               ratio = coin close / reference close (DSL: zscore(close / btc("close"), n))
  roc{ref}{k} ratio change over k bars, %
  dd{ref}{n}  ratio / highest(ratio, n) - 1   (0 = the ratio is at an n-bar high)
  up{ref}{n}  ratio / lowest(ratio, n) - 1    (0 = the ratio is at an n-bar low)
  sma{ref}{n} ratio / sma(ratio, n) - 1
  h{ref}{W}   hedge-ratio spread z: log coin - beta * log ref, beta = OLS slope over the W bars BEFORE the row's bar,
              deviation of the row's bar from that window's fitted line, in the window's residual std
  r{ref}{k}   beta-hedged cumulative residual return over k bars / (residual daily std over the prior 60 bars * sqrt(k))
  ref letters: b = BTC, e = ETH, k = equal-weight basket of the month's top-20 (excluding the coin), K = top-40
  Pair (dynamic partner) features p{W}: partner = highest return correlation over the W bars before the row's bar among
  the month's top-40; zp, pcor, padf (Engle-Granger style AR(1) t-stat of the fitted residual), phl (half-life, bars).

  .venv/bin/python -I scripts/research/crypto_round7/relative/panel.py
"""

from __future__ import annotations

import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

from edgewise.strategies.expr import Evaluator  # noqa: E402
from edgewise.ta.indicators import atr as atr_fn  # noqa: E402

# ── own-coin features (DSL evaluator) ───────────────────────────────────────────────────────────────────────────
EXPR: dict[str, str] = {"cl": "(close - low) / (high - low)", "rvol20": "rvol(20)", "rsi14": "rsi(close, 14)",
                        "rsi7": "rsi(close, 7)", "z20": "zscore(close, 20)", "rng_atr": "(high - low) / atr(14)"}
for n in (10, 20, 50, 100, 200):
    EXPR[f"sma{n}"] = f"sma(close, {n})"
for k in (1, 3, 7, 14, 30, 60):
    EXPR[f"roc{k}"] = f"roc(close, {k})"
for n in (20, 30, 60, 100):
    EXPR[f"hh{n}"] = f"close / highest(high, {n}) - 1"
    EXPR[f"ll{n}"] = f"close / lowest(low, {n}) - 1"
for k in (7, 30):
    EXPR[f"b_roc{k}"] = f"btc('roc(close, {k})')"
EXPR.update({"b_up200": "btc('close > sma(close, 200)')", "b_up50": "btc('close > sma(close, 50)')",
             "b_up100": "btc('close > sma(close, 100)')", "b_rsi14": "btc('rsi(close, 14)')",
             "b_dd60": "btc('close / highest(high, 60) - 1')", "b_z20": "btc('zscore(close, 20)')"})


def listing_frame(args: tuple[str, int, pd.DataFrame]) -> pd.DataFrame:
    sym, k, seg = args
    seg = seg.copy()
    seg.attrs["symbol"] = f"BINANCE:{sym}"
    ev = Evaluator(seg)
    out = pd.DataFrame(index=seg.index)
    for c in ("open", "high", "low", "close", "volume", "quote_volume"):
        out[c] = seg[c].to_numpy(float)
    out["atr14"] = atr_fn(seg[["open", "high", "low", "close", "volume"]], 14).to_numpy()
    for name, e in EXPR.items():
        v = ev.eval(e)
        out[name] = (v if isinstance(v, pd.Series) else pd.Series(v, index=seg.index)).to_numpy(float)
    out["qv30"] = out["quote_volume"].shift(1).rolling(30, min_periods=20).mean()
    out["sym"], out["listing"], out["bar"] = sym, k, np.arange(len(out))
    out["n_bars"] = len(out)
    return out


def own_panel(jobs: list) -> pd.DataFrame:
    with mp.get_context("fork").Pool(3) as p:
        parts = p.map(listing_frame, jobs, chunksize=4)
    panel = pd.concat(parts)
    panel.index.name = "time"
    return panel


# ── wide relative features ──────────────────────────────────────────────────────────────────────────────────────
def roll_feats(R: pd.DataFrame, tag: str, zs=(10, 20, 30, 60, 90, 120, 180), rocs=(1, 2, 3, 5, 7, 10, 14, 21, 30, 60, 90),
               dds=(10, 20, 30, 50, 100, 200), smas=(10, 20, 50, 100, 200)) -> dict[str, pd.DataFrame]:
    """Ratio-matrix features, same definitions as the DSL functions (rolling windows, min_periods = n)."""
    out = {}
    for n in zs:
        out[f"z{tag}{n}"] = (R - R.rolling(n).mean()) / R.rolling(n).std()
    for k in rocs:
        out[f"roc{tag}{k}"] = 100 * (R / R.shift(k) - 1)
    for n in dds:
        out[f"dd{tag}{n}"] = R / R.rolling(n).max() - 1
        out[f"up{tag}{n}"] = R / R.rolling(n).min() - 1
    for n in smas:
        out[f"sma{tag}{n}"] = R / R.rolling(n).mean() - 1
    return out


def hedge_feats(Lc: pd.DataFrame, Lr: pd.DataFrame | pd.Series, tag: str, ws=(30, 60, 120, 250), ks=(3, 5, 7, 10, 14)) -> dict:
    """OLS-hedged spread z (window ends the bar BEFORE the row's bar) and cumulative hedged residual return z."""
    out = {}
    ref = Lr if isinstance(Lr, pd.DataFrame) else pd.DataFrame({c: Lr for c in Lc.columns})
    ref = ref.where(Lc.notna())
    for w in ws:
        mi, mr = Lc.rolling(w).mean().shift(1), ref.rolling(w).mean().shift(1)
        vi, vr = Lc.rolling(w).var().shift(1), ref.rolling(w).var().shift(1)
        cv = (Lc * ref).rolling(w).mean().shift(1) - mi * mr
        cv = cv * w / (w - 1)  # sample covariance, matching rolling var
        beta = cv / vr
        resvar = (vi - 2 * beta * cv + beta ** 2 * vr).clip(lower=1e-12)
        out[f"h{tag}{w}"] = ((Lc - beta * ref) - (mi - beta * mr)) / np.sqrt(resvar)
    ri, rr = Lc.diff(), ref.diff()
    for w in (60,):
        mi, mr = ri.rolling(w).mean().shift(1), rr.rolling(w).mean().shift(1)
        vr = rr.rolling(w).var().shift(1)
        cv = ((ri * rr).rolling(w).mean().shift(1) - mi * mr) * w / (w - 1)
        beta = cv / vr
        res = ri - beta * rr
        sd = (ri.rolling(w).var().shift(1) - 2 * beta * cv + beta ** 2 * vr).clip(lower=1e-12) ** 0.5
        for k in ks:
            out[f"r{tag}{k}"] = res.rolling(k).sum() / (sd * np.sqrt(k))
    return out


def basket_matrix(Lc: pd.DataFrame, members: dict[str, list[str]], cols: list[str], top_n: int) -> pd.DataFrame:
    """Per coin-listing column: log level of the equal-weight (daily rebalanced) basket of the day's month top-`top_n`
    members, excluding the coin itself. NaN on days with fewer than 5 peers with a return."""
    r = Lc.diff()
    month = Lc.index.strftime("%Y-%m")
    sym_of = np.array([c.split("#")[0] for c in cols])
    M = np.zeros(Lc.shape, bool)
    col_idx: dict[str, list[int]] = {}
    for j, s in enumerate(sym_of):
        col_idx.setdefault(s, []).append(j)
    for mth in np.unique(month):
        rows = np.flatnonzero(month == mth)
        for s in members.get(mth, [])[:top_n]:
            for j in col_idx.get(s, []):
                M[rows, j] = True
    rv = r.to_numpy()
    ok = M & np.isfinite(rv)
    S = np.where(ok, rv, 0.0).sum(axis=1)
    n = ok.sum(axis=1)
    own_ok = ok & np.isfinite(rv)
    bret = (S[:, None] - np.where(own_ok, rv, 0.0)) / np.where((n[:, None] - own_ok) >= 5, n[:, None] - own_ok, np.nan)
    bret = np.where(np.isfinite(rv), bret, np.nan)   # only on days the coin itself has a bar
    cb = np.cumsum(np.nan_to_num(bret), axis=0)
    out = np.where(np.isfinite(bret), cb, np.nan)
    return pd.DataFrame(out, index=Lc.index, columns=Lc.columns)


def pair_feats(Lc: pd.DataFrame, cols: list[str], members: dict[str, list[str]], ws=(60, 120, 250)) -> dict[str, np.ndarray]:
    """Dynamic partner: for each coin-listing and day t, the month's top-40 member (other symbol) with the highest return
    correlation over the W bars t-W..t-1; OLS hedge on log prices over the same window; z of bar t's deviation; ADF-style
    AR(1) t-stat and half-life of the fitted residual over the window. Only bars before t fit anything."""
    T, N = Lc.shape
    L = Lc.to_numpy()
    r = np.diff(L, axis=0, prepend=np.nan)
    month = Lc.index.strftime("%Y-%m")
    sym_of = np.array([c.split("#")[0] for c in cols])
    out = {f"{k}{w}": np.full((T, N), np.nan, np.float32) for w in ws for k in ("zp", "pcor", "padf", "phl", "pbeta")}
    mem_cols: dict[str, np.ndarray] = {}
    for mth in np.unique(month):
        names = set(members.get(mth, [])[:40])
        mem_cols[mth] = np.flatnonzero(np.isin(sym_of, list(names)))
    for w in ws:
        for t in range(w + 2, T):
            pc = mem_cols[month[t]]
            if len(pc) < 5:
                continue
            Lw, rw = L[t - w:t], r[t - w:t]            # the w bars BEFORE bar t
            okc = np.isfinite(Lw).all(axis=0) & np.isfinite(L[t])
            if okc.sum() < 6:
                continue
            tc = np.flatnonzero(okc)                    # targets: full window and a bar today
            pcs = pc[okc[pc]]
            if len(pcs) < 5:
                continue
            A = rw[:, tc] - rw[:, tc].mean(axis=0)
            B = rw[:, pcs] - rw[:, pcs].mean(axis=0)
            A /= np.maximum(np.linalg.norm(A, axis=0), 1e-12)
            B /= np.maximum(np.linalg.norm(B, axis=0), 1e-12)
            C = A.T @ B                                  # corr (targets x partners)
            self_mask = sym_of[tc][:, None] == sym_of[pcs][None, :]
            C = np.where(self_mask, -2, C)
            best = C.argmax(axis=1)
            pj = pcs[best]
            cor = C[np.arange(len(tc)), best]
            x = Lw[:, pj]                                # partner log price over window
            y = Lw[:, tc]
            xm, ym = x.mean(axis=0), y.mean(axis=0)
            vx = ((x - xm) ** 2).sum(axis=0)
            beta = ((x - xm) * (y - ym)).sum(axis=0) / np.maximum(vx, 1e-12)
            e = (y - ym) - beta * (x - xm)               # residual over the window (mean zero)
            sd = np.maximum(e.std(axis=0, ddof=1), 1e-9)
            et = (L[t, tc] - ym) - beta * (L[t, pj] - xm)
            z = et / sd
            # AR(1) on the residual: de_s = a + phi * e_{s-1}
            e0, de = e[:-1], np.diff(e, axis=0)
            e0m = e0 - e0.mean(axis=0)
            phi = (e0m * (de - de.mean(axis=0))).sum(axis=0) / np.maximum((e0m ** 2).sum(axis=0), 1e-12)
            res = (de - de.mean(axis=0)) - phi * e0m
            se = np.sqrt((res ** 2).sum(axis=0) / (len(de) - 2) / np.maximum((e0m ** 2).sum(axis=0), 1e-12))
            adf = phi / np.maximum(se, 1e-12)
            hl = np.where(phi < 0, -np.log(2) / np.log(np.clip(1 + phi, 1e-6, None)), np.inf)
            out[f"zp{w}"][t, tc] = z
            out[f"pcor{w}"][t, tc] = cor
            out[f"padf{w}"][t, tc] = adf
            out[f"phl{w}"][t, tc] = np.minimum(hl, 999)
            out[f"pbeta{w}"][t, tc] = beta
    return out


def build() -> pd.DataFrame:
    f = lib.OUT / "panel.parquet"
    syms = sorted({s for v in lib.members("top250").values() for s in v}
                  | {s for v in lib.perp_flags().values() for s in v if lib.load(s) is not None} | {"BTCUSDT", "ETHUSDT"})
    jobs = []
    for s in syms:
        d = lib.load(s)
        if d is None or d.empty:
            continue
        for k, seg in enumerate(lib.r2.segments(d[["open", "high", "low", "close", "volume"]].join(d["quote_volume"]), "1d")):
            jobs.append((s, k, seg))
    print(len(syms), "coins,", len(jobs), "listings", flush=True)
    t0 = time.time()
    panel = own_panel(jobs)
    assert panel.index.max() < lib.CUT
    print(f"own features {panel.shape} in {time.time() - t0:.0f}s", flush=True)
    # wide close, one column per listing
    cols = [f"{s}#{k}" for s, k, _ in jobs]
    cal = pd.date_range(panel.index.min(), panel.index.max(), freq="D")
    Cw = pd.DataFrame({f"{s}#{k}": seg["close"].reindex(cal) for s, k, seg in jobs}, index=cal)
    Lc = np.log(Cw)
    members = lib.members("top40")
    feats: dict[str, pd.DataFrame] = {}
    b, e = Cw["BTCUSDT#0"], Cw["ETHUSDT#0"]
    for tag, ref in (("b", b), ("e", e)):
        R = Cw.div(ref, axis=0)
        R[f"{'BTCUSDT' if tag == 'b' else 'ETHUSDT'}#0"] = np.nan
        sub = dict(roll_feats(R, tag)) if tag == "b" else dict(roll_feats(R, tag, zs=(20, 30, 60, 90), rocs=(1, 3, 7, 14, 30, 60),
                                                                          dds=(20, 50, 100), smas=(20, 50, 100)))
        feats.update(sub)
        hf = hedge_feats(Lc, np.log(ref), tag)
        for v in hf.values():
            v[f"{'BTCUSDT' if tag == 'b' else 'ETHUSDT'}#0"] = np.nan   # a reference has no spread against itself
        feats.update(hf)
    for tag, topn in (("k", 20), ("K", 40)):
        cb = basket_matrix(Lc, members, cols, topn)
        R = np.exp(Lc - cb)
        feats.update(roll_feats(R, tag, zs=(10, 20, 30, 60, 90), rocs=(1, 3, 7, 14, 30, 60), dds=(20, 50, 100), smas=(20, 50, 100)))
        feats.update(hedge_feats(Lc, cb, tag, ws=(60, 120), ks=(3, 5, 7, 14)))
    # market-wide series (same for every coin): ETH/BTC ratio and the alt basket (top-20 incl. all, ex BTC) over BTC
    eb = (e / b)
    mk = {}
    for n in (10, 20, 30, 60, 90, 120):
        mk[f"eb_z{n}"] = (eb - eb.rolling(n).mean()) / eb.rolling(n).std()
    for k in (1, 3, 7, 14, 30, 60):
        mk[f"eb_roc{k}"] = 100 * (eb / eb.shift(k) - 1)
    for n in (20, 50, 100, 200):
        mk[f"eb_sma{n}"] = eb / eb.rolling(n).mean() - 1
    for n in (20, 50, 100):
        mk[f"eb_dd{n}"] = eb / eb.rolling(n).max() - 1
        mk[f"eb_up{n}"] = eb / eb.rolling(n).min() - 1
    # alt basket = equal-weight top-20 members excluding BTC and ETH, vs BTC
    rr = Lc.diff()
    month = Lc.index.strftime("%Y-%m")
    sym_of = np.array([c.split("#")[0] for c in cols])
    Mx = np.zeros(Lc.shape, bool)
    for mth in np.unique(month):
        names = [s for s in members.get(mth, [])[:25] if s not in ("BTCUSDT", "ETHUSDT")][:20]
        Mx[np.flatnonzero(month == mth)] = np.isin(sym_of, names)[None, :]
    rv = rr.to_numpy()
    okm = Mx & np.isfinite(rv)
    alt_r = pd.Series(np.where(okm.sum(axis=1) >= 5, np.where(okm, rv, 0).sum(axis=1) / np.maximum(okm.sum(axis=1), 1), np.nan), index=cal)
    alt = np.exp(alt_r.fillna(0).cumsum())
    ab = alt / b
    for n in (10, 20, 30, 60, 90):
        mk[f"ab_z{n}"] = (ab - ab.rolling(n).mean()) / ab.rolling(n).std()
    for k in (1, 3, 7, 14, 30, 60):
        mk[f"ab_roc{k}"] = 100 * (ab / ab.shift(k) - 1)
    for n in (20, 50, 100):
        mk[f"ab_sma{n}"] = ab / ab.rolling(n).mean() - 1
    mk["alt_up50"] = alt / alt.rolling(50).mean() - 1
    mk["alt_roc30"] = 100 * (alt / alt.shift(30) - 1)
    # dynamic pair features
    t1 = time.time()
    pf = pair_feats(Lc, cols, members)
    print(f"pair features in {time.time() - t1:.0f}s", flush=True)
    # stack to the long panel rows
    di = cal.get_indexer(panel.index)
    colpos = {c: i for i, c in enumerate(cols)}
    ci = np.array([colpos[f"{s}#{k}"] for s, k in zip(panel["sym"], panel["listing"], strict=True)])
    new = {}
    for name, W in feats.items():
        new[name] = W.to_numpy(np.float32)[di, ci]
    for name, S in mk.items():
        new[name] = S.to_numpy(np.float32)[di]
    for name, A in pf.items():
        new[name] = A[di, ci]
    panel = pd.concat([panel, pd.DataFrame(new, index=panel.index)], axis=1)
    month = panel.index.strftime("%Y-%m")
    for name in ("top40", "top100", "top150", "top250"):
        mem = {m: set(v) for m, v in lib.members(name).items()}
        panel[name] = [s in mem.get(m, ()) for s, m in zip(panel["sym"], month, strict=True)]
    pfl = lib.perp_flags()
    panel["perp"] = [s in pfl.get(m, ()) for s, m in zip(panel["sym"], month, strict=True)]
    # BTC rows carry no ratio to themselves
    panel.to_parquet(f)
    print(f"panel {panel.shape} in {time.time() - t0:.0f}s -> {f}", flush=True)
    return panel


if __name__ == "__main__":
    build()
