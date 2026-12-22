"""Part C (PREREG_C.md): Kullamagi breakout, Minervini template + VCP, episodic pivot, through the official engine with
signals computed here (forced into the engine), plus both controls.

  .venv/bin/python scripts/research/round16/w3_idx/c_run.py [--workers 4] [--limit N] [--c4 C1-x,C2-y]
Writes out/c_trades.parquet (or out/c4_trades.parquet with --c4).
"""
from __future__ import annotations

import argparse
import time
import zlib
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np
import pandas as pd
import yaml

import w3common as K

C, w, batch = K.C, K.w, K.batch
SPECS = K.HERE / "specs"
FLOOR, MINPX = 5e9, 200
N_RANDOM = 5
KEEP = ["entry_time", "exit_time", "entry", "exit", "stop", "qty", "pnl", "r", "bars", "reason"]

XA = {"exit_when": "close < sma(close, 10)"}
XB10 = {"exit_when": "close < sma(close, 20)"}
XC = {"exit_when": "close < sma(close, 10)", "manage": {"partials": [{"at_r": 2.0, "pct": 33}], "breakeven_at_r": 2.0}}
M_XA = {"target": {"type": "percent", "value": 20}}
M_XB = {"exit_when": "close < sma(close, 50)", "time_stop_bars": 126}
M_XC = {"exit_when": "close < sma(close, 50)", "time_stop_bars": 126,
        "manage": {"partials": [{"at_r": 2.0, "pct": 50}], "breakeven_at_r": 2.0}}
KQ_STOP = {"stop": "high - low", "mkt": "close - low"}
MV_STOP = "min(close - lowest(low, 10), 0.08 * close)"
# version -> (signal set, entry stop bars or 0 = market, stop expr, exit dict)
VERSIONS = {
    "C1-1": ("kq_stop", 1, KQ_STOP["stop"], XA), "C1-2": ("kq_stop", 1, KQ_STOP["stop"], XB10),
    "C1-3": ("kq_stop", 1, KQ_STOP["stop"], XC), "C1-4": ("kq_mkt", 0, KQ_STOP["mkt"], XA),
    "C1-5": ("kq_mkt", 0, KQ_STOP["mkt"], XB10), "C1-6": ("kq_mkt", 0, KQ_STOP["mkt"], XC),
    "C1-7": ("kq_stop_g2", 1, KQ_STOP["stop"], XA), "C1-8": ("kq_mkt_g2", 0, KQ_STOP["mkt"], XA),
    "C2-1": ("mv_mkt", 0, MV_STOP, M_XA), "C2-2": ("mv_mkt", 0, MV_STOP, M_XB), "C2-3": ("mv_mkt", 0, MV_STOP, M_XC),
    "C2-4": ("mv_stop", 2, MV_STOP, M_XA), "C2-5": ("mv_stop", 2, MV_STOP, M_XB), "C2-6": ("mv_stop", 2, MV_STOP, M_XC),
    "C2-7": ("mv_mkt_f", 0, MV_STOP, M_XB), "C2-8": ("mv_mkt_g2", 0, MV_STOP, M_XB),
    "C3-1": ("ep10", 0, "close - low", XA), "C3-2": ("ep10", 0, "close - low", XB10),
    "C3-3": ("ep10", 2, "close - low", XA), "C3-4": ("ep10", 2, "close - low", XB10),
    "C3-5": ("ep75", 0, "close - low", XA),
}
G: dict = {}


def spec_yaml(v: str, entry_bars: int, stop: str, ex: dict) -> dict:
    exit_ = {"stop": {"type": "expr", "value": stop}, "target": {"type": "none"}, "time_stop_bars": 60}
    exit_ |= ex
    return {"name": f"R16 W3 {v}", "status": "research", "kind": "swing", "market": "idx", "symbols": ["IDX:BBRI"],
            "timeframe": "1d", "start": "2000-01-01", "end": None, "indicators": {},
            "long": {"rules": ["close > 0"], "confluences": {"min_score": 0, "items": []}}, "short": None,
            **({"entry": {"stop": {"within_bars": entry_bars}}} if entry_bars else {}),
            "exit": exit_, "risk": {"initial_equity": 100000000, "risk_per_trade_pct": 1.0, "max_position_pct": 20},
            "costs": "market"}


def write_specs(extra: dict | None = None) -> None:
    SPECS.mkdir(exist_ok=True)
    for v, (_, eb, st, ex) in {**VERSIONS, **(extra or {})}.items():
        (SPECS / f"{v}.yaml").write_text(yaml.safe_dump(spec_yaml(v, eb, st, ex), sort_keys=False), encoding="utf-8")


@lru_cache(maxsize=64)
def spec(v: str):
    return K.load_spec(SPECS / f"{v}.yaml")


def ihsg() -> pd.DataFrame:
    r = K.idx_regimes()
    c = r["close"].astype(float)
    s10, s20 = c.rolling(10).mean(), c.rolling(20).mean()
    f1020 = (s10 > s20) & (s10 > s10.shift(1)) & (s20 > s20.shift(1))
    return pd.DataFrame({"f1020": f1020, "bull": r["regime"] == "bull", "regime": r["regime"]})


def frame(sym: str, d: pd.DataFrame) -> pd.DataFrame:
    df = d[["open", "high", "low", "close", "volume"]].copy()
    df.index = pd.DatetimeIndex(d.index).tz_localize("UTC")
    df.attrs["symbol"] = sym
    df.attrs["ppy"] = 242
    return df


def r2_90(c: pd.Series) -> pd.Series:
    """R-squared of ln(close) on time over the last 90 sessions (closed bars only)."""
    y = np.log(c.where(c > 0))
    n = 90
    x = np.arange(n, dtype=float)
    xm, xv = x.mean(), ((x - x.mean()) ** 2).sum()
    yy = y.to_numpy()
    out = np.full(len(yy), np.nan)
    for i in range(n - 1, len(yy)):
        w_ = yy[i - n + 1:i + 1]
        if np.isnan(w_).any():
            continue
        b = ((x - xm) * (w_ - w_.mean())).sum() / xv
        res = w_ - (w_.mean() + b * (x - xm))
        tot = ((w_ - w_.mean()) ** 2).sum()
        out[i] = 1 - (res ** 2).sum() / tot if tot > 0 else np.nan
    return pd.Series(out, index=c.index)


def signals(sym: str, d: pd.DataFrame, rs: pd.Series, mk: pd.DataFrame) -> tuple[dict[str, np.ndarray], np.ndarray, np.ndarray]:
    from edgewise.ta import indicators as ind
    o, h, l, c, v = (d[k].astype(float) for k in ("open", "high", "low", "close", "volume"))
    atr = ind.atr(frame(sym, d), 14).to_numpy()
    atr = pd.Series(atr, index=d.index)
    val20 = (c * v).rolling(20).mean()
    univ = (val20 >= FLOOR) & (c >= MINPX)
    f1020 = mk["f1020"].reindex(d.index).fillna(False).astype(bool)
    bull = mk["bull"].reindex(d.index).fillna(False).astype(bool)
    ma10, ma20, ma50 = c.rolling(10).mean(), c.rolling(20).mean(), c.rolling(50).mean()
    ma150, ma200 = c.rolling(150).mean(), c.rolling(200).mean()
    hh10, ll10 = h.rolling(10).max(), l.rolling(10).min()
    # C1 Kullamagi
    run63 = c / l.rolling(63).min() >= 1.30
    base10 = (hh10 - ll10) / c <= 0.15
    above = (c > ma10) & (c > ma20)
    kq_setup = run63 & base10 & above
    kq_stop_core = kq_setup & (c >= 0.97 * hh10) & ((h - l) <= atr) & univ
    kq_mkt_core = (c > hh10.shift(1)) & run63.shift(1, fill_value=False) & base10.shift(1, fill_value=False) & above \
        & ((c - l) <= atr) & univ
    # C2 Minervini
    tt = (c > ma150) & (c > ma200) & (ma150 > ma200) & (ma200 > ma200.shift(22)) & (ma50 > ma150) & (c > ma50) \
        & (c >= 1.30 * l.rolling(252).min()) & (c >= 0.75 * h.rolling(252).max()) & (rs.reindex(d.index) >= 70)
    r1 = (hh10 - ll10) / hh10
    r2, r3 = r1.shift(10), r1.shift(20)
    vcp = (r3 > r2) & (r2 > r1) & (r1 <= 0.10) & (v.rolling(5).mean() < v.rolling(50).mean())
    below52 = hh10 < h.rolling(252).max()
    rvol = v / v.rolling(20).mean()
    pre = (tt & vcp & below52)
    mv_mkt = pre.shift(1, fill_value=False) & (c > hh10.shift(1)) & (rvol >= 1.5) & univ
    mv_stop = pre & (c >= 0.97 * hh10) & univ
    # C3 episodic pivot
    gap = o / c.shift(1) - 1
    big_vol = v >= 3 * v.rolling(50).mean().shift(1)
    held = (c >= o) & ((c - l) >= 0.5 * (h - l)) & (h > l) & (o != c)
    liq_prev = (val20.shift(1) >= FLOOR) & (c.shift(1) >= MINPX)
    ep = big_vol & held & liq_prev
    sets = {"kq_stop": kq_stop_core & f1020, "kq_mkt": kq_mkt_core & f1020, "kq_stop_g2": kq_stop_core & bull,
            "kq_mkt_g2": kq_mkt_core & bull, "mv_mkt": mv_mkt, "mv_stop": mv_stop, "mv_mkt_f": mv_mkt & f1020,
            "mv_mkt_g2": mv_mkt & bull, "ep10": ep & (gap >= 0.10), "ep75": ep & (gap >= 0.075)}
    sets = {k: x.fillna(False).to_numpy(bool) for k, x in sets.items()}
    band = np.select([val20 >= 50e9, val20 >= 12e9, val20 >= FLOOR], [3, 2, 1], 0)
    return sets, univ.fillna(False).to_numpy(bool), band


def _init(c4: str) -> None:
    K.prime()
    G["rs"] = pd.read_parquet(K.OUT / "c_rs.parquet")
    G["mk"] = ihsg()
    G["rand"] = pd.read_parquet(K.OUT / "c_random.parquet") if (K.OUT / "c_random.parquet").exists() and not c4 else None
    G["c4"] = [x for x in c4.split(",") if x]


def run_mask(v: str, sym: str, df: pd.DataFrame, sig: pd.DataFrame, mask: np.ndarray, k: float, full_dn, up_locked) -> list[dict]:
    if not mask.any():
        return []
    ss = batch.stock_spec(spec(v), "swing", sym, None, None, None)
    tr = w.run_gated(ss, df, sym.split(":")[1], sig, None, cost_k=k, forced=mask)
    if tr.empty:
        return []
    tr = K.fix_locked_exits(tr[KEEP].copy(), df, full_dn, ss, k)
    eb = int(((ss.raw.get("entry") or {}).get("stop") or {}).get("within_bars") or 0)
    gi = df.index.get_indexer(tr["entry_time"])
    out = []
    for row, j in zip(tr.itertuples(index=False), gi, strict=True):
        cand = [q for q in range(max(j - max(eb, 1), 0), j) if mask[q]]
        if not cand or up_locked[j]:
            continue
        out.append({"sig_day": df.index[cand[-1]].tz_localize(None), "entry_day": df.index[j].tz_localize(None),
                    "exit_day": row.exit_time.tz_localize(None).normalize(), "r": float(row.r),
                    "pct": 100 * float(row.pnl) / abs(float(row.entry) * float(row.qty)), "bars": int(row.bars),
                    "reason": str(row.reason), "entry": float(row.entry), "stop": float(row.stop),
                    "exit_locked": bool(row.exit_locked)})
    return out


def job(sym: str) -> tuple[list[dict], list[dict], list[str]]:
    d = C.panel()[sym]
    df = frame(sym, d)
    if len(df) < batch.MIN_BARS:
        return [], [], []
    rs = G["rs"]
    rs_s = rs[rs["sym"] == sym].set_index("day")["rs"] if len(rs) else pd.Series(dtype=float)
    sets, univ, band = signals(sym, d, rs_s, G["mk"])
    if G["c4"]:
        r2 = (r2_90(d["close"].astype(float)) >= 0.65).to_numpy()
    days_num = ((d.index - C.DAY0).days).to_numpy()
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    _, up_locked, _, full_dn, _ = C.lock_flags(days_num, o, h, l, c)
    rng = np.random.default_rng(zlib.crc32(sym.encode()) ^ 1616)
    rows, sigrows, errs = [], [], []
    n = len(df)
    # the universe table for the random control (pass 1 only)
    if G["rand"] is None and not G["c4"]:
        for q in np.flatnonzero(univ & (band > 0)):
            sigrows.append({"sym": sym, "day": d.index[q], "band": int(band[q]), "kind": "U"})
    versions = {f"{b}+R2": VERSIONS[b] for b in G["c4"]} if G["c4"] else VERSIONS
    for v, (setname, _, _, _) in versions.items():
        base_v = v.split("+")[0]
        mask = sets[setname] & (r2 if "+R2" in v else True)
        if not mask.any() and G["rand"] is None:
            continue
        sig = w.base_signals(batch.stock_spec(spec(base_v), "swing", sym, None, None, None), df)
        if G["rand"] is None and not G["c4"]:
            for q in np.flatnonzero(mask):
                sigrows.append({"sym": sym, "day": d.index[q], "band": int(band[q]), "kind": v})
        try:
            if G["rand"] is not None:
                rr = G["rand"]
                picks = rr[(rr["sym"] == sym) & (rr["kind"] == v)]
                if len(picks):
                    rm = np.isin(d.index.to_numpy(), pd.to_datetime(picks["day"]).to_numpy())
                    for t in run_mask(base_v, sym, df, sig, rm, 1.0, full_dn, up_locked):
                        rows.append(t | {"version": v, "kind": "RND", "k": 1.0, "sym": sym})
                continue
            for k in (1.0, 2.0):
                for t in run_mask(base_v, sym, df, sig, mask, k, full_dn, up_locked):
                    rows.append(t | {"version": v, "kind": "REAL", "k": k, "sym": sym, "band": int(band[df.index.get_indexer([pd.Timestamp(t['sig_day']).tz_localize('UTC')])[0]])})
            # shifted control: each signal moved forward by a random 1-7 sessions
            sh = np.zeros(n, bool)
            for q in np.flatnonzero(mask):
                j = q + int(rng.integers(1, 8))
                if j < n:
                    sh[j] = True
            for t in run_mask(base_v, sym, df, sig, sh, 1.0, full_dn, up_locked):
                rows.append(t | {"version": v, "kind": "SHIFT", "k": 1.0, "sym": sym})
        except Exception as e:  # noqa: BLE001 - reported
            errs.append(f"{sym} {v}: {type(e).__name__}: {str(e)[:100]}")
    return rows, sigrows, errs


def rs_frame(syms: list[str]) -> pd.DataFrame:
    """252-session return percentile (0-100) among the day's universe (Rp 5 bn floor, close >= 200)."""
    p = C.panel()
    rets, uni = {}, {}
    for s in syms:
        d = p[s]
        c = d["close"].astype(float)
        rets[s] = c / c.shift(252) - 1
        uni[s] = ((c * d["volume"]).rolling(20).mean() >= FLOOR) & (c >= MINPX)
    R, U = pd.DataFrame(rets), pd.DataFrame(uni).fillna(False)
    pct = R.where(U).rank(axis=1, pct=True) * 100
    out = pct.stack().rename("rs").reset_index()
    out.columns = ["day", "sym", "rs"]
    return out


def random_picks(sig: pd.DataFrame) -> pd.DataFrame:
    """N_RANDOM random same-session, same-band universe stocks per signal (pass 2's RND control)."""
    rng = np.random.default_rng(16)
    U = sig[sig["kind"] == "U"]
    pools = {key: g["sym"].to_numpy() for key, g in U.groupby(["day", "band"])}
    out = []
    for (v, day, band), g in sig[sig["kind"] != "U"].groupby(["kind", "day", "band"]):
        pool = pools.get((day, band))
        if pool is None or not len(pool):
            continue
        for s in rng.choice(pool, size=N_RANDOM * len(g), replace=True):
            out.append({"sym": s, "day": day, "kind": v})
    return pd.DataFrame(out).drop_duplicates()


def main(workers: int, limit: int | None, c4: str) -> None:
    write_specs()
    syms = sorted(C.panel())[: limit or None]
    if not (K.OUT / "c_rs.parquet").exists():
        rs_frame(sorted(C.panel())).to_parquet(K.OUT / "c_rs.parquet", index=False)
    t0 = time.time()
    passes = ["sig", "rnd"] if not c4 else ["c4"]
    for ps in passes:
        if ps == "rnd":
            sig = pd.read_parquet(K.OUT / "c_signals.parquet")
            random_picks(sig).to_parquet(K.OUT / "c_random.parquet", index=False)
        elif ps == "sig":
            (K.OUT / "c_random.parquet").unlink(missing_ok=True)
        rows, sigrows, errs = [], [], []
        with ProcessPoolExecutor(workers, initializer=_init, initargs=(c4,)) as ex:
            for i, (r, s, e) in enumerate(ex.map(job, syms, chunksize=4)):
                rows += r
                sigrows += s
                errs += e
                if i % 200 == 0:
                    print(f"{ps} {i}/{len(syms)} {time.time() - t0:.0f}s", flush=True)
        t = pd.DataFrame(rows)
        tag = "_test" if limit else ""
        if ps == "sig":
            pd.DataFrame(sigrows).to_parquet(K.OUT / "c_signals.parquet", index=False)
            t.to_parquet(K.OUT / f"c_trades_real{tag}.parquet", index=False)
        elif ps == "rnd":
            t[t["kind"] == "RND"].to_parquet(K.OUT / f"c_trades_rnd{tag}.parquet", index=False)
        else:
            t.to_parquet(K.OUT / f"c4_trades{tag}.parquet", index=False)
        (K.OUT / f"c_errors_{ps}.txt").write_text("\n".join(errs), encoding="utf-8")
        print(f"{ps}: {len(t)} rows, {len(errs)} errors, {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--c4", default="")
    a = ap.parse_args()
    main(a.workers, a.limit, a.c4)
