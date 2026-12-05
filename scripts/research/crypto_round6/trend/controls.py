"""Random-entry checks (round 4 amendment 1), same exits, on the repo engine.

Each control entry is one engine.run on the bars from its signal day on (cap + 3 bars): `engine.build_signals` is
patched to return the version's real signal frame (built once per coin by spec.build_signals on the whole listing)
with the entry flag set only on that signal day, and `engine.atr_fn` returns the whole-listing ATR, so stops, exit
rules, management and time limits are exactly the version's. `verify` re-runs every real trade this way and must
reproduce its R.

any day : each real trade is replaced by the same coin on a random signal day inside the version's market filter
          (its market rules true on the signal day), entry month a member month, entry inside the same window.
same day: each real trade is replaced by a random other coin eligible on the same signal day (member that month, a
          bar on the signal and entry days, the market rules true, a finite stop).
200 draws each; the percentile is the share of draws whose mean R is below the real mean R.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import common as C
import search as S
from edgewise.backtest import batch, engine
from edgewise.strategies.expr import Evaluator
from edgewise.strategies.spec import build_signals, load_spec

_orig_bs, _orig_atr = engine.build_signals, engine.atr_fn
_CTX: dict = {}


def _bs(spec, df):
    sig = _CTX["sig"].loc[df.index].copy()
    side = "long_entry" if _CTX["dir"] == 1 else "short_entry"
    sig["long_entry"] = False
    sig["short_entry"] = False
    sig.iloc[0, sig.columns.get_loc(side)] = True
    return sig


def _atr(df, n=14):
    key = int(n)
    if key not in _CTX["atr"]:
        _CTX["atr"][key] = _orig_atr(_CTX["seg"], key)
    return _CTX["atr"][key].loc[df.index]


class Coin:
    """One coin's listings with the version's signals, market filter and single-entry outcomes (memoised)."""

    def __init__(self, v: dict, sym: str):
        self.v = S.full(v)
        self.dir = 1 if self.v["side"] == "L" else -1
        spec = load_spec(S.write_spec(v))
        self.segs = []
        for seg in S.coin_segments(sym):
            s = batch.stock_spec(spec, "swing", f"BINANCE:{sym}", S.CAP_DAYS, None, int(batch.MODES["swing"]["soft_days"]))
            sig = build_signals(s, seg)
            rules = S.MKT[self.v["mkt"]][0 if self.dir == 1 else 1]
            ev = Evaluator(seg)
            mf = pd.Series(True, index=seg.index)
            for r in rules:
                mf &= ev.eval_bool(r)
            sd = sig["stop_dist" if self.dir == 1 else "stop_dist_short"].to_numpy(float)
            self.segs.append({"seg": seg, "s": s, "sig": sig, "mf": mf.to_numpy(bool), "sd": sd,
                              "costs": engine.Costs.from_spec(s), "atr": {}})
        self.sym, self.memo = sym, {}

    def signal_days(self):
        """(segment k, bar i) for every bar whose next bar exists: candidate signal days."""
        for k, g in enumerate(self.segs):
            for i in range(len(g["seg"]) - 1):
                yield k, i

    def eligible(self, k: int, i: int) -> bool:
        g = self.segs[k]
        return bool(g["mf"][i]) and np.isfinite(g["sd"][i]) and g["sd"][i] > 0

    def entry_time(self, k: int, i: int) -> pd.Timestamp:
        return self.segs[k]["seg"].index[i + 1]

    def outcome(self, k: int, i: int, cost_mult: float = 1.0) -> float:
        key = (k, i, cost_mult)
        if key in self.memo:
            return self.memo[key]
        g = self.segs[k]
        n = int(self.v["cap"] or S.CAP_DAYS) + 3
        sl = g["seg"].iloc[i:i + n + 1]
        _CTX.update(sig=g["sig"], dir=self.dir, seg=g["seg"], atr=g["atr"])
        engine.build_signals, engine.atr_fn = _bs, _atr
        try:
            costs = g["costs"] if cost_mult == 1 else g["costs"].scaled(cost_mult)
            t = engine.run(g["s"], sl, f"BINANCE:{self.sym}", costs=costs).trades
        finally:
            engine.build_signals, engine.atr_fn = _orig_bs, _orig_atr
        r = float(t["r"].iloc[0]) if len(t) else np.nan
        self.memo[key] = r
        return r

    def locate(self, entry_time: pd.Timestamp) -> tuple[int, int] | None:
        for k, g in enumerate(self.segs):
            idx = g["seg"].index
            j = idx.searchsorted(entry_time)
            if j < len(idx) and idx[j] == entry_time and j >= 1:
                return k, j - 1
        return None


def bounds(win: str, v: dict) -> tuple[pd.Timestamp, pd.Timestamp]:
    """[lo, hi) entry-time bounds of a window (the same as search.window)."""
    if win == "train":
        return pd.Timestamp("2000-01-01", tz="UTC"), S.train_end(v) + pd.Timedelta("1D")
    return C.VAL_START, C.VAL_END + pd.Timedelta("1D")


def verify(v: dict, T: pd.DataFrame, coins: dict) -> tuple[int, float]:
    """Every real trade re-run as a single entry: count and largest |R difference|."""
    worst, n = 0.0, 0
    for _, x in T.iterrows():
        c = coins[x["symbol"]]
        loc = c.locate(x["entry_time"])
        r = c.outcome(*loc)
        worst = max(worst, abs(r - float(x["r"])))
        n += 1
    return n, worst


def checks(v: dict, T: pd.DataFrame, win: str, draws: int = 200, seed: int = 7) -> dict:
    """Both random checks for the trades T (one window). T must be this version's member-month trades in `win`."""
    mem = S.universe(v)[1]
    memb = {m: set(x) for m, x in mem.items()}
    rng = np.random.default_rng(seed)
    coins: dict[str, Coin] = {}

    def coin(s: str) -> Coin:
        if s not in coins:
            coins[s] = Coin(v, s)
        return coins[s]

    for s in T["symbol"].unique():
        coin(s)
    n_ver, worst = verify(v, T, coins)
    real = float(T["r"].mean())
    # any day: pools per coin
    lo, hi = bounds(win, v)
    pools: dict[str, list[tuple[int, int]]] = {}
    for s, c in coins.items():
        pools[s] = [(k, i) for k, i in c.signal_days() if lo <= c.entry_time(k, i) < hi and c.eligible(k, i)
                    and s in memb.get(f"{c.entry_time(k, i):%Y-%m}", ())]
    rows = [(x["symbol"]) for _, x in T.iterrows() if pools.get(x["symbol"])]
    any_means = []
    for _ in range(draws):
        rs = []
        for s in rows:
            k, i = pools[s][rng.integers(len(pools[s]))]
            rs.append(coins[s].outcome(k, i))
        any_means.append(np.nanmean(rs))
    # same day: other eligible coins on the same signal day
    syms_all = S.universe(v)[0]
    same_pool: dict[pd.Timestamp, list[tuple[str, int, int]]] = {}
    for et in T["entry_time"].unique():
        et = pd.Timestamp(et)
        m = f"{et:%Y-%m}"
        cand = []
        for s in syms_all:
            if s not in memb.get(m, ()):
                continue
            c = coin(s)
            loc = c.locate(et)
            if loc and c.eligible(*loc):
                cand.append((s, *loc))
        same_pool[et] = cand
    same_means = []
    for _ in range(draws):
        rs = []
        for _, x in T.iterrows():
            cand = [z for z in same_pool[pd.Timestamp(x["entry_time"])] if z[0] != x["symbol"]]
            if not cand:
                continue
            s, k, i = cand[rng.integers(len(cand))]
            rs.append(coins[s].outcome(k, i))
        same_means.append(np.nanmean(rs))
    a, b = np.array(any_means), np.array(same_means)
    return {"real_mean_r": round(real, 4), "verified": n_ver, "verify_max_diff": float(worst),
            "any_pct": round(100 * float((a < real).mean()), 1), "any_mean": round(float(a.mean()), 4),
            "any_p95": round(float(np.percentile(a, 95)), 4), "any_trades": len(rows),
            "same_pct": round(100 * float((b < real).mean()), 1), "same_mean": round(float(b.mean()), 4),
            "same_p95": round(float(np.percentile(b, 95)), 4),
            "same_days_without_peer": int(sum(1 for z in same_pool.values() if len(z) <= 1))}
