"""The swing screener replayed on every past day and coin with the app's own rules (src/lemma): how many conditions of each strategy held, whether it fired, its stop,
the six chart checks for both sides, and the usual chart patterns. Row d uses daily bars closed by the end of UTC day d. a2_replay.py [part of 4]
data/pat_<part>.npz: name -> day x coin uint8/float32 for the coins of this part (every fourth)."""
import sys
import time

sys.path.insert(0, "src")
from lib import *

from lemma.screener import hunt
from lemma.strategies import expr
from lemma.strategies.spec import build_signals, load_spec
from lemma.ta import indicators as ind
from lemma.ta import structure as stc
from lemma.ta import volatility as vol
from lemma.ta import zones

part = int(sys.argv[1])
o, h, l, c, q = (daily(k) for k in ("open", "high", "low", "close", "qv"))
ix = days.tz_localize("UTC")


def frame(j):
    d = pd.DataFrame({"open": o[:, j], "high": h[:, j], "low": l[:, j], "close": c[:, j], "volume": q[:, j]}, index=ix).astype(float)
    a = np.flatnonzero(np.isfinite(c[:, j]))
    d = d.iloc[a[0]:a[-1] + 1]
    d["close"] = d.close.ffill()
    for k in ("open", "high", "low"):
        d[k] = d[k].fillna(d.close)
    d["volume"] = d.volume.fillna(0)
    return d


btc = frame(keys.index("binance:BTCUSDT"))
expr._btc_bars = lambda tf, start, end: btc  # the perpetual's own daily bars, no network
bret = btc.close.pct_change(20)
SP = {"donchian": "crypto-trend-donchian", "squeeze": "crypto-squeeze-breakout", "crash": "crypto-crash-rebound-v2"}
spec = {k: load_spec(Path("strategies") / f"{v}.yaml") for k, v in SP.items()}
lo, hi = hunt.config()["volatility_regime"]
mine = list(range(part, len(coins), 4))
OUT = {}


def keep(name, s, j, dtype="uint8"):
    a = OUT.setdefault(name, np.full((len(days), len(mine)), 0 if dtype == "uint8" else np.nan, dtype))
    a[ix.get_indexer(s.index), j] = s.fillna(0).to_numpy() if dtype == "uint8" else s.to_numpy("float32")


def swing(x, up, kind):
    p = stc._pivots(x, 3, kind).dropna()
    s = (p > p.shift(1)) if up else (p < p.shift(1))
    return s.where(p.shift(1).notna()).reindex(x.index).ffill().fillna(False).astype(bool)


t0, errs = time.time(), []
for n, i in enumerate(mine):
    df = frame(i)
    if len(df) < 60:
        continue
    df.attrs["symbol"], df.attrs["ppy"] = keys[i].upper() + ".P", 365
    try:
        for k, sp in spec.items():
            s = build_signals(sp, df)
            conds = [f"long_rule::{x}" for x in range(len(sp.long.rules))] + [f"long_conf::{x['name']}" for x in sp.long.confluences]
            keep(f"{k}_share", s[conds].fillna(False).astype(bool).mean(axis=1), n, "float32")
            keep(f"{k}_fired", s["long_entry"], n)
            keep(f"{k}_stop", s["stop_dist"] / df.close, n, "float32")
        cl, v = df.close, df.volume
        e20, e50, e200, atr = ind.ema(cl, 20), ind.ema(cl, 50), ind.ema(cl, 200), ind.atr(df, 14)
        keep("atrp", atr / cl, n, "float32")
        long_enough = pd.Series(np.arange(len(df)) >= 209, df.index)
        av = v.rolling(20).mean().shift(1)
        volume = (v / av >= 1.5) | (v.rolling(3).mean() / av >= 1.3)
        yz = vol.yang_zhang(df, 20, 365.)
        yzp = 100 * (yz.rolling(250, min_periods=100).rank(method="min") - 1) / yz.rolling(250, min_periods=100).count()
        rsx = cl.pct_change(20) - bret.reindex(df.index)
        lv = {1: {"ob": zones.in_ob_bull(df), "zone": zones.in_demand(df), "fvg": stc.in_fvg_bull(df), "sr": zones.near_support(df), "gold": zones.golden_zone(df)},
              -1: {"ob": zones.in_ob_bear(df), "zone": zones.in_supply(df), "fvg": stc.in_fvg_bear(df), "sr": zones.near_resistance(df), "gold": zones.golden_zone(df, direction="down")}}
        for g, nm in ((1, "L"), (-1, "S")):
            f = {"trend": long_enough & (g * (cl - e200) > 0) & (g * (e50 - e200) > 0) & (g * (e50 - e50.shift(10)) > 0),
                 "structure": swing(df.high, g > 0, "high") & swing(df.low, g > 0, "low"), "volume": volume,
                 "level": pd.concat([x.fillna(False).astype(bool) for x in lv[g].values()], axis=1).any(axis=1).astype(float).rolling(2, min_periods=1).max() > 0,
                 "rs": g * rsx > 0, "volreg": (yzp >= lo) & (yzp <= hi)}
            for k, x in f.items():
                keep(f"{nm}_{k}", x, n)
            keep(f"{nm}_checks", sum(x.fillna(False).astype(int) for x in f.values()), n)
            for k, x in lv[g].items():
                keep(f"{nm}_{k}", x, n)
        # the usual patterns, long side then short side
        r14 = ind.rsi(cl, 14)
        up, dn = (cl > e50) & (e50 > e200), (cl < e50) & (e50 < e200)
        body, rng = cl - df.open, df.high - df.low
        P = {"L_break20": cl > df.high.rolling(20).max().shift(1), "S_break20": cl < df.low.rolling(20).min().shift(1),
             "L_break55": cl > df.high.rolling(55).max().shift(1), "S_break55": cl < df.low.rolling(55).min().shift(1),
             "L_pullback": up & (df.low <= e20) & (cl > e20), "S_pullback": dn & (df.high >= e20) & (cl < e20),
             "L_rsi": r14 < 30, "S_rsi": r14 > 70,
             "L_engulf": (body > 0) & (body.shift(1) < 0) & (cl > df.open.shift(1)) & (df.open <= cl.shift(1)), "S_engulf": (body < 0) & (body.shift(1) > 0) & (cl < df.open.shift(1)) & (df.open >= cl.shift(1)),
             "L_sweep": (df.low < df.low.rolling(20).min().shift(1)) & (cl > df.low.rolling(20).min().shift(1)), "S_sweep": (df.high > df.high.rolling(20).max().shift(1)) & (cl < df.high.rolling(20).max().shift(1)),
             "L_macd": (ind.ema(cl, 12) - ind.ema(cl, 26)).pipe(lambda m: (m > ind.ema(m, 9)) & (m.shift(1) <= ind.ema(m, 9).shift(1))),
             "S_macd": (ind.ema(cl, 12) - ind.ema(cl, 26)).pipe(lambda m: (m < ind.ema(m, 9)) & (m.shift(1) >= ind.ema(m, 9).shift(1)))}
        nr = rng <= rng.rolling(7).min()
        P["L_nr7"], P["S_nr7"] = nr & up, nr & dn
        for k, x in P.items():
            keep(k, x, n)
    except Exception as e:  # noqa: BLE001 - one coin that cannot be read is counted, not fatal
        errs.append(f"{keys[i]}: {type(e).__name__}: {str(e)[:90]}")
    if n % 40 == 0:
        print(n, round(time.time() - t0), "s", flush=True)
np.savez_compressed(H / f"data/pat_{part}.npz", idx=np.array(mine), **OUT)
print("done", len(mine), "coins, errors", len(errs), errs[:4], round(time.time() - t0), "s")
