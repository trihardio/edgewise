"""The nine hourly IDX files as written, on hourly bars of April 2020 to January 2023 (Kaggle) and December 2024 to December 2026 (Yahoo, app
cache), with the app's own signals, one tick a side at the bar's price, 0.15% / 0.25% fees and the live floor of Rp 1 bn a day known the evening
before. Each file also with a bull-market gate, a strong-stock floor and slower exits. hourly.py <window>; writes data/hourly_<window>.pkl."""
import pickle
import time

from base import *  # noqa: F403

sys.path.insert(0, str(RES / "idx_round13/w1_replay"))
import w1_common as w1  # noqa: E402
from lemma.ta.indicators import atr, ema  # noqa: E402

STEMS = [f"idx-intraday-{x}" for x in ("abcd-reversal-v3", "gap-down-reversal-v3", "gap-down-reversal-v4", "opening-range-break-v3", "prior-day-high-break-v3", "rsi2-snapback-v3", "squeeze-release-v3", "sweep-reclaim-v3", "vwap-reclaim-v3")]
EX = ["file", "as the app grades it (5 days, 15 days)", "ema350, stop 5", "trail 6 atr of 70 bars, stop 5", "out after 5 days, stop 5", "CONTROL: file exit, random hour in the same state", "CONTROL: trail, random hour in the same state", "CONTROL: trail, any stock, same market hours", "trail, one hour late"]
TRIG = [["abcd('bull', 3)", "close > open"], *[["gap_pct <= -1.5", "close > day_open", "hour('Asia/Jakarta') == 10"]] * 2, ["close > or_high", "rvol(20) > 1.2", "hour('Asia/Jakarta') <= 11"],
        ["crosses_above(close, y_high)", "adx(14) > 20", "efficiency(close, 12) > 0.35"], ["rsi2 < 8"], ["prev(sq, 1) > 0", "sq < 1", "close > bb_up", "macd_hist(close) > 0"], ["low < y_low", "close > y_low"], ["prev(close, 1) < prev(vw, 1)", "close > vw"]]

if __name__ == "__main__":
    win = sys.argv[1]; m = panel(); patch(m); t0 = time.time(); days = m["C"].index; rows = []; seen = short = failed = 0
    m["R"] = m["R"].ffill(); val, cols = m["val20"].to_numpy(float), {c[4:]: j for j, c in enumerate(m["C"].columns)}; Cf = m["C"].ffill().to_numpy(float); Rf = m["R"].to_numpy(float)
    mom = (m["C"].ffill() / m["C"].ffill().shift(252) - 1).to_numpy(float); vol = m["C"].ffill().pct_change().rolling(250, min_periods=200).std().to_numpy(float) * 242 ** .5
    codes = [c for c in (w1.design_codes() if win == "design" else w1.replay_codes()) if c in cols]; specs = [(s, spec_of(s)) for s in STEMS]; rng = np.random.default_rng(22); assert all(r_ in s_.long.rules for (_, s_), t_ in zip(specs, TRIG) for r_ in t_); print(win, "codes", len(codes), flush=True)
    for n_, code in enumerate(codes):
        df = w1.bars(win, code)
        if len(df) < 400: short += 1; continue
        df = df[~df.index.duplicated()]; df.attrs["symbol"] = f"IDX:{code}"; j = cols[code]
        d = days.searchsorted(w1.local_day(df.index).tz_localize(None) if w1.local_day(df.index).tz is not None else w1.local_day(df.index)); prev = np.maximum(np.minimum(d, len(days)) - 1, 0); liq = val[prev, j] >= FLOOR
        if not liq.any(): continue
        seen += 1; o, h, l, c = (df[x].to_numpy(float) for x in ("open", "high", "low", "close")); lu, ld = _locks(f"IDX:{code}", o, h, l, c); slip = tick(c) / c; tk = tick(h); jd = {pd.Timestamp(x).tz_localize(None).normalize() for x in w1.jump_days(df)}; dt = days[np.minimum(d, len(days) - 1)]
        dl = df.close.groupby(dt).transform("last").to_numpy(float) if len(set(dt)) else c; a14, a70, e350 = atr(df, 14).to_numpy(), atr(df, 70), ema(df.close, 350).to_numpy(); tr = (df.close.rolling(70).max() - 6 * a70).to_numpy(); S = mom[prev, j] / vol[prev, j]; bull = (m["reg"].to_numpy()[prev] > 0)
        for si, (stem, sp) in enumerate(specs):
            try: s = build_signals(sp, df)
            except Exception as e: failed += 1; print(code, stem, repr(e)[:80]) if failed < 5 else None; continue  # noqa: BLE001, E701, E702
            ent = np.flatnonzero(s["long_entry"].to_numpy(bool) & liq)
            free = np.ones(len(c), bool)                         # the state without the trigger: every other rule and the points
            for q_, rule in enumerate(sp.long.rules): free &= True if rule in TRIG[si] else s[f"long_rule::{q_}"].to_numpy(bool)  # noqa: E701
            free &= (s["long_score"].to_numpy(float) >= float(sp.long.min_score)) & liq & (rng.random(len(c)) < .1) & (pd.DatetimeIndex(df.index).tz_convert("Asia/Jakarta").hour >= 10)
            mk = np.ones(len(c), bool)
            for q_, rule in enumerate(sp.long.rules): mk &= s[f"long_rule::{q_}"].to_numpy(bool) if "breadth" in rule else True  # noqa: E701
            anyst = mk & liq & (rng.random(len(c)) < .004) & (pd.DatetimeIndex(df.index).tz_convert("Asia/Jakarta").hour >= 10); start = {5: np.flatnonzero(free), 6: np.flatnonzero(free), 7: np.flatnonzero(anyst), 8: ent[ent + 1 < len(c)] + 1}
            if not len(ent) and not free.any() and not anyst.any(): continue
            man, sd, xl = manage_of(sp), s["stop_dist"].to_numpy(float), np.asarray(s["exit_long"], bool); pl = dict(man, tstop=None, soft=None, be=None, parts=[], locks=[], trail=None); ta = atr(df, man["trail"][0]).to_numpy() if man["trail"] else None
            for ei, (mn, x, q, ta_) in enumerate(((man, xl, sd, ta), (dict(man, tstop=105, soft=35), xl, sd, ta), (pl, c < e350, 5 * a14, None), (pl, c < tr, 5 * a14, None), (dict(pl, tstop=35), np.zeros(len(c), bool), 5 * a14, None), (man, xl, sd, ta), *[(pl, c < tr, 5 * a14, None)] * 3)):
                for co in (1., 2.):
                    if co == 2. and ei not in (0, 3): continue
                    for a, i, p, x_, px, r, ds, why in walk(o, h, l, c, start.get(ei, ent).tolist(), q, x, lu, ld, slip * co, tk, mn, ta_, BUY * co, SELL * co):
                        if any(dt[i] < z <= dt[x_] for z in jd): continue
                        k = min(d[i], len(days) - 1); rows.append((si, ei, co, j, k, p * Cf[k, j] / dl[i], min(d[x_], len(days) - 1), r, ds, 3, S[a], bull[a], prev[a]))
    t = pd.DataFrame(rows, columns=["si", "ex", "cost", "j", "tin", "pin", "tout", "ret", "dist", "why", "S", "bull", "sig"]); t["R"] = t.ret / t.dist
    pickle.dump(t, open(DATA / f"hourly_{win}.pkl", "wb")); print("stocks", seen, "too short", short, "failed", failed, "trades", len(t), "days", t.tin.nunique(), days[t.tin.min()].date(), days[t.tin.max()].date(), round(time.time() - t0), "s")
