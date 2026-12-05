"""Round 8, listing coverage: the FROZEN Listing Decay Short (strategies/crypto-listing-decay-short.yaml, unchanged) on
listing groups whose listing date is defined differently. Design only: decisions before 2024-07-01.

Rule (frozen): short when 10 <= age <= 24 and close < previous close; stop = max(5-bar high - close, 5% of close) above
the signal close; entry at the next open; 2R target, half off at 1R with the stop to break-even, 60-bar time stop;
fee 0.1% a side, slippage 0.1% (alts), funding flat 0.03%/day or the coin's real settlements. Trades run through the
round-7 simulator `sim.simulate` unchanged (verified trade by trade against the real engine in round 7). Age = calendar
days from the listing day (the live `listing_age()` definition); a halt does not reset it; a trade never crosses a gap
of more than 2 days (the bars are split into segments there, as in round 7).

Groups (listing day / bars / funding):
  B-spot-first   Binance perps whose coin's live spot pair began >= 3 days before the perp: first spot bar / Binance perp
                 bars from the perp's first candle / Binance funding archive. (The known result, on perp bars.)
  B-perp-first   every other Binance perp: the perp's first traded candle / same bars / same funding.
     of which B-perp-only = no spot bar before the perp's age 3 (sub no_spot or spot_later).
  Y-new          Bybit USDT perps whose coin has no Binance spot or perp bar before (Bybit listing - 3 days): Bybit's first
                 daily kline (checked against launchTime) / Bybit daily klines / Bybit funding history.
  Y-old          Bybit USDT perps of coins already on Binance more than 3 days before the Bybit listing (placebo).
Controls (same exits and costs): (i) every day at age 10-24, no down-day trigger; (ii) 200 draws: each rule trade
replaced by the same rule (down day, same stop and exits) on the same signal day on a random Binance perp whose coin is
more than 24 days past its first Binance bar (spot or perp).

HARD GUARD: every bar and funding row dated 2024-07-01 or later is dropped before the panel is built; asserted; the max
date used is printed.

  .venv/bin/python -I scripts/research/round8/listing-coverage/study.py
"""
from __future__ import annotations

import json
import sys
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "crypto_round7" / "listing"))
import common as C  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import sim  # noqa: E402  (round-7 simulator, unchanged; importing it loads round-7 lib with its own 2024-07-01 guard)

A0, A1 = 10, 24                       # frozen age window
STOP_N, MIN_DIST = 5, 0.05            # frozen stop
TARGET, HOLD = ("rr", 2.0), 60        # frozen exits
MAN = {"partials": [{"at_r": 1, "pct": 50}], "breakeven_at_r": 1}
GAP = pd.Timedelta("2D")
D3 = pd.Timedelta("3D")
NONCOIN_BYBIT = {"PAXG", "XAUT"}      # gold tokens (commodities)


class Panel:
    """Duck-typed twin of sim.Panel for sim.simulate: rows = (instance, day), contiguous per segment."""

    def __init__(self, frames: list[pd.DataFrame]):
        d = pd.concat(frames, ignore_index=True)
        assert (d["time"] < C.CUT).all()
        self.df = d
        self.n = len(d)
        self.o, self.h, self.l, self.c = (d[k].astype(float).tolist() for k in ("open", "high", "low", "close"))
        seg = pd.factorize(d["key"] + "#" + d["seg"].astype(str))[0]
        last = np.r_[seg[1:] != seg[:-1], True]
        self.is_last = last
        end = np.empty(self.n, np.int64)
        e = self.n - 1
        for i in range(self.n - 1, -1, -1):
            if last[i]:
                e = i
            end[i] = e
        self.end = end
        self.slip = np.full(self.n, sim.SLIP_ALT)
        self.fc = d["fc"].to_numpy(float)
        self.day = ((d["time"] - C.EPOCH).dt.days).to_numpy()
        self.year = d["time"].dt.year.to_numpy()
        self.key = d["key"].to_numpy()
        self.atr_list = None


def frame(key: str, bars: pd.DataFrame, funding: pd.Series | None) -> pd.DataFrame:
    """Rows of one instrument: segments, per-segment prev close and 5-bar high, cumulative real funding before the open."""
    bars = bars[bars.index < C.CUT].sort_index()                       # guard again
    assert bars.empty or bars.index.max() < C.CUT
    cut = [0, *np.flatnonzero(pd.Series(bars.index).diff().gt(GAP).to_numpy()), len(bars)]
    parts = []
    for k, (a, b) in enumerate(pairwise(cut)):
        s = bars.iloc[a:b]
        f = pd.DataFrame({"time": s.index, "open": s["open"].to_numpy(), "high": s["high"].to_numpy(),
                          "low": s["low"].to_numpy(), "close": s["close"].to_numpy(),
                          "qv": s["quote_volume"].to_numpy()})
        f["seg"] = k
        f["prev_c"] = f["close"].shift(1)
        f["hh5"] = f["high"].rolling(STOP_N).max()
        parts.append(f)
    f = pd.concat(parts, ignore_index=True)
    f["key"] = key
    f["fc"] = np.nan
    if funding is not None and len(funding):
        funding = funding[funding.index < C.CUT].sort_index()
        cum = funding.cumsum()
        ft = cum.index.as_unit("ns").asi8
        t = pd.DatetimeIndex(f["time"]).as_unit("ns").asi8
        pos = ft.searchsorted(t, side="left") - 1
        v = np.where(pos >= 0, cum.to_numpy()[np.clip(pos, 0, None)], 0.0)
        v[t <= ft[0]] = np.nan
        v[t > ft[-1] + 86_400_000_000_000] = np.nan      # series ended (or cache stops): no real funding known
        f["fc"] = v
    return f


# ── instances ──────────────────────────────────────────────────────────────────────────────────────────────────
def binance_instances(E: pd.DataFrame, B: pd.DataFrame, fund: dict[str, pd.Series]):
    """Frames and group metadata of Binance perps (events table from binance_events.py, daily perp bars, funding)."""
    B = B[B.index < C.CUT]
    frames, meta = [], []
    for r in E.itertuples():
        bars = B[B.perp == r.perp]
        fr = frame("B:" + r.perp, bars, fund.get(r.perp))
        frames.append(fr)
        listing = r.spot_start if r.cls == "spot_first" else r.perp_first
        first_any = min(x for x in (r.first_spot_ever, r.perp_first) if pd.notna(x))
        meta.append({"key": "B:" + r.perp, "coin": r.coin, "group": "B-spot-first" if r.cls == "spot_first" else "B-perp-first",
                     "sub": r.sub, "listing": listing.floor("D"), "first_binance": first_any.floor("D"),
                     "has_fund": r.fund_n > 0})
    return frames, pd.DataFrame(meta)


def binance_first_bars(E: pd.DataFrame, spot_first: dict[str, pd.Timestamp]) -> dict[str, pd.Timestamp]:
    """Coin -> first Binance bar (spot any segment, or perp). `spot_first`: spot symbol -> its first bar (cut data)."""
    out: dict[str, pd.Timestamp] = {}
    for r in E.itertuples():
        t = min(x for x in (r.first_spot_ever, r.perp_first) if pd.notna(x)).floor("D")
        out[r.coin] = min(out.get(r.coin, t), t)
    for s, t in spot_first.items():                  # spot-only coins (no perp)
        c = C.ALIAS.get(s[:-4], C.norm(s[:-4]))
        out[c] = min(out.get(c, t.floor("D")), t.floor("D"))
    return out


def bybit_instances(ins: pd.DataFrame, Bb: pd.DataFrame, Fb: pd.DataFrame, first_bin: dict[str, pd.Timestamp],
                    launch_from: pd.Timestamp | None = None):
    """Bybit USDT perps launched before the cut (and on/after `launch_from`): frames, group metadata, dropped list."""
    p = ins[(ins.contractType == "LinearPerpetual") & (ins.quoteCoin == "USDT") & (ins.launchTime < C.CUT)].copy()
    Bb = Bb[Bb.index < C.CUT]
    Fb = Fb[Fb.index < C.CUT]
    p["coin"] = [C.ALIAS.get(b, C.norm(b)) for b in p.baseCoin]
    p = p.sort_values("launchTime")
    if launch_from is not None:      # duplicates are still judged against every earlier launch
        early = set(p[p.launchTime < launch_from].coin)
        p = p[p.launchTime >= launch_from]
    else:
        early = set()
    frames, meta, drop = [], [], []
    seen: set[str] = set(early)
    for r in p.itertuples():
        why = None
        bars = Bb[(Bb.symbol == r.symbol) & (Bb.volume > 0)]
        if r.coin in NONCOIN_BYBIT:
            why = "non-coin (gold token)"
        elif r.coin in seen:
            why = "duplicate of an older Bybit perp of the same coin"
        elif bars.empty:
            why = "no klines served"
        elif bars.index[0] < r.launchTime.floor("D") - pd.Timedelta("1D"):
            why = "klines before launchTime (relaunch, listing day unknown)"
        seen.add(r.coin)
        if why:
            drop.append({"symbol": r.symbol, "launch": r.launchTime, "status": r.status, "why": why})
            continue
        lst = bars.index[0].floor("D")
        fb = first_bin.get(r.coin)
        grp = "Y-new" if (fb is None or fb >= lst - D3) else "Y-old"
        f = Fb[Fb.symbol == r.symbol]["rate"]
        frames.append(frame("Y:" + r.symbol, bars, f if len(f) else None))
        meta.append({"key": "Y:" + r.symbol, "coin": r.coin, "group": grp, "sub": r.status, "listing": lst,
                     "first_binance": fb, "has_fund": len(f) > 0, "launch_gap_days": (lst - r.launchTime.floor("D")).days})
    return frames, pd.DataFrame(meta), pd.DataFrame(drop)


# ── signals and stats ───────────────────────────────────────────────────────────────────────────────────────────
def ages(P: Panel, M: pd.DataFrame, col: str) -> np.ndarray:
    m = M.set_index("key")[col]
    lday = ((pd.to_datetime(m, utc=True) - C.EPOCH).dt.days).reindex(P.key).to_numpy(float)
    return P.day - lday


def rule_sig(P: Panel, age: np.ndarray, trigger: bool = True, d0: int | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Signal rows (decision at the row's close) and stop distances; d0 = first allowed decision day (days since epoch)."""
    c = np.asarray(P.c)
    hh = P.df["hh5"].to_numpy(float)
    with np.errstate(invalid="ignore"):
        dist = np.maximum(hh - c, MIN_DIST * c)
        m = (age >= A0) & (age <= A1) & np.isfinite(dist) & (dist > 0)
        if d0 is not None:
            m &= P.day >= d0
        if trigger:
            m &= c < P.df["prev_c"].to_numpy(float)
    return np.flatnonzero(m), dist


def run(P, sig, dist, cost=1.0, real=False, one=True):
    return sim.simulate(P, sig, -1, dist, HOLD, TARGET, MAN, None, cost, real, one)


def stats(P: Panel, a: dict, a_flat: dict, a2: dict, M: pd.DataFrame) -> dict:
    r, i = a["r"], a["i"]
    if not len(r):
        return {"trades": 0}
    w, lo = r[r > 0], r[r <= 0]
    sig_day = P.day[i - 1]
    g = pd.Series(r).groupby(sig_day).mean()
    coin = pd.Series(P.key[i]).map(M.set_index("key")["coin"]).to_numpy()
    df = pd.DataFrame({"r": r, "coin": coin, "y": P.year[i]})
    top3 = df.groupby("coin").r.sum().nlargest(3).index
    yrs = {int(y): [int((df.y == y).sum()), round(float(df.r[df.y == y].mean()), 3)] for y in sorted(df.y.unique())}
    fr = P.fc[a["k"]] - P.fc[i]          # real funding received by the short over the trade, fraction of notional
    cut_open = (a["why"] == 3) & (P.day[a["k"]] == C.day_of(C.CUT - pd.Timedelta("1D")))   # still open on the last design bar
    return {"trades": int(len(r)), "entry_days": int(len(g)), "coins": int(len(set(coin))),
            "win": round(100 * len(w) / len(r), 1), "exp_r": round(float(r.mean()), 4),
            "exp_r_flat": round(float(a_flat["r"].mean()), 4), "exp_r_2x": round(float(a2["r"].mean()), 4),
            "pf": round(float(w.sum() / -lo.sum()), 3) if lo.sum() < 0 else None,
            "t_day": round(float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))), 2) if len(g) > 2 else None,
            "wo_best3_coins": round(float(df[~df.coin.isin(top3)].r.mean()), 4) if (~df.coin.isin(top3)).any() else None,
            "real_funding_trades": int(np.isfinite(fr).sum()),
            "funding_pct_mean": round(100 * float(np.nanmean(fr)), 3), "funding_pct_median": round(100 * float(np.nanmedian(fr)), 3),
            "funding_paid_share": round(float(np.mean(fr[np.isfinite(fr)] < 0)), 3),
            "open_at_cut": int(cut_open.sum()), "exp_r_wo_open_at_cut": round(float(r[~cut_open].mean()), 4),
            "by_year": yrs, "exits": {int(k): int(v) for k, v in zip(*np.unique(a["why"], return_counts=True), strict=True)}}


def same_day_draws(Ppool: Panel, pool_sig: np.ndarray, sig_days: np.ndarray, dist: np.ndarray, draws: int = 200,
                   seed: int = 1) -> np.ndarray:
    """Mean R (real funding) of each draw: every rule trade replaced by a random pool signal on the same signal day."""
    rng = np.random.default_rng(seed)
    byday = pd.Series(pool_sig).groupby(Ppool.day[pool_sig]).apply(np.asarray).to_dict()
    days = [d for d in sig_days if d in byday]
    out = []
    for _ in range(draws):
        pick = np.sort(np.array([rng.choice(byday[d]) for d in days], np.int64))
        a = run(Ppool, pick, dist, real=True, one=False)
        out.append(float(a["r"].mean()) if len(a["r"]) else np.nan)
    return np.asarray(out), len(days)


def _near(m: pd.DataFrame) -> pd.Series:
    """Binance first bar within 3 days either side of the Bybit listing (a simultaneous listing)."""
    fb = pd.to_datetime(m.first_binance, utc=True)
    return fb.notna() & ((fb - m.listing).abs() <= D3)


def evaluate(PB: Panel, BM: pd.DataFrame, PY: Panel, YM: pd.DataFrame, out: Path, d0: int | None = None) -> dict:
    """Every group: the frozen rule (1x real funding, 1x flat, 2x), both controls; decisions from day d0 on (None: all).
    Writes trades_<group>.csv and results.json to `out`."""

    # pool for the same-day control: Binance perps more than 24 days past the coin's first Binance bar
    age_pool = PB.day - ((pd.to_datetime(BM.set_index("key")["first_binance"], utc=True) - C.EPOCH).dt.days).reindex(PB.key).to_numpy(float)
    c = np.asarray(PB.c)
    hh = PB.df["hh5"].to_numpy(float)
    with np.errstate(invalid="ignore"):
        dist_pool = np.maximum(hh - c, MIN_DIST * c)
        pool = np.flatnonzero((age_pool > A1) & np.isfinite(dist_pool) & (c < PB.df["prev_c"].to_numpy(float)) & ~PB.is_last)

    groups = [("B-spot-first", PB, BM, "listing", lambda m: m.group == "B-spot-first"),
              ("B-perp-first", PB, BM, "listing", lambda m: m.group == "B-perp-first"),
              ("B-perp-only", PB, BM, "listing", lambda m: m["sub"].isin(["no_spot", "spot_later"])),
              ("B-perp-first-sim", PB, BM, "listing", lambda m: m["sub"] == "sim"),
              ("Y-new", PY, YM, "listing", lambda m: m.group == "Y-new"),
              ("Y-new-same-time", PY, YM, "listing", lambda m: (m.group == "Y-new") & _near(m)),
              ("Y-new-bybit-first", PY, YM, "listing", lambda m: (m.group == "Y-new") & ~_near(m)),
              ("Y-new-no-binance", PY, YM, "listing", lambda m: (m.group == "Y-new") & m.first_binance.isna()),
              ("Y-old", PY, YM, "listing", lambda m: m.group == "Y-old")]
    res = {}
    for name, P, M, col, sel in groups:
        Mg = M[sel(M)]
        age = ages(P, M, col)
        age[~np.isin(P.key, Mg.key.to_numpy())] = np.nan
        lo = Mg.listing + pd.Timedelta(days=A1)
        ev = Mg[((Mg.listing + pd.Timedelta(days=A0)) < C.CUT) & ((lo >= C.EPOCH + pd.Timedelta(days=d0)) if d0 is not None else True)]
        sig, dist = rule_sig(P, age, d0=d0)
        a, af, a2 = run(P, sig, dist, real=True), run(P, sig, dist), run(P, sig, dist, cost=2.0)
        st = stats(P, a, af, a2, M)
        st["listings"] = int(len(ev))
        st["listings_by_year"] = {int(k): int(v) for k, v in ev.listing.dt.year.value_counts().sort_index().items()}
        st["with_funding_series"] = int(Mg.has_fund.sum())
        csig, cdist = rule_sig(P, age, trigger=False, d0=d0)
        ca = run(P, csig, cdist, real=True)
        st["ctrl_every_day"] = {"trades": int(len(ca["r"])), "exp_r": round(float(ca["r"].mean()), 4) if len(ca["r"]) else None}
        if len(a["r"]):
            dr, nd = same_day_draws(PB, pool, P.day[a["i"] - 1], dist_pool)
            st["ctrl_same_day"] = {"draw_mean": round(float(np.nanmean(dr)), 4), "rule_beats_pct": round(100 * float(np.mean(dr < a["r"].mean())), 1),
                                   "days_with_pool": nd}
        res[name] = st
        tr = pd.DataFrame({"key": P.key[a["i"]], "entry": P.df["time"].to_numpy()[a["i"]],
                           "exit": P.df["time"].to_numpy()[a["k"]], "r": a["r"], "r_flat": af["r"], "why": a["why"]})
        tr.to_csv(out / f"trades_{name}.csv", index=False)
        print(name, json.dumps({k: v for k, v in st.items() if k not in ("by_year", "listings_by_year", "exits")}))
        print("   by year", st["by_year"], "| listings", st["listings_by_year"], "| exits", st["exits"])
    (out / "results.json").write_text(json.dumps(res, indent=1, default=str))
    return res


def main():
    E = pd.read_parquet(C.OUT / "binance_events.parquet")
    B = pd.read_parquet(C.OUT / "binance_perp_1d.parquet")
    fund = {p: f for p in E.perp if (f := C.binance_funding(p)) is not None}
    bf, BM = binance_instances(E, B, fund)
    PB = Panel(bf)
    spot_first = {s: d.index[0] for s in C.spot_symbols() if (d := C.spot_daily(s)) is not None}
    first_bin = binance_first_bars(E, spot_first)
    yf, YM, YD = bybit_instances(pd.read_parquet(C.OUT / "bybit_instruments.parquet"),
                                 pd.read_parquet(C.OUT / "bybit_bars_1d.parquet"),
                                 pd.read_parquet(C.OUT / "bybit_funding.parquet"), first_bin)
    PY = Panel(yf)
    mx = max(PB.df["time"].max(), PY.df["time"].max())
    assert mx < C.CUT
    print("HARD GUARD: max bar date used", mx.date(), "| Binance rows", PB.n, "Bybit rows", PY.n)
    YD.to_csv(C.OUT / "bybit_dropped.csv", index=False)
    YM.to_csv(C.OUT / "bybit_groups.csv", index=False)
    BM.to_csv(C.OUT / "binance_groups.csv", index=False)
    evaluate(PB, BM, PY, YM, C.OUT)
    (C.OUT / "results.json").replace(C.OUT / "design_results.json")
    print("Bybit dropped:", YD.groupby("why").size().to_dict() if len(YD) else {})


if __name__ == "__main__":
    main()
