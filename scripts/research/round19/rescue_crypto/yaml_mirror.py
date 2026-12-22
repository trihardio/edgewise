"""The D/F crypto files as written (their own stop, target, exit and time stop) and the exact mirror of every trade.
Exits are checked on 1h bars. If stop and target fall in one hour the side being tested gets the worse one."""
import time, warnings
from common import *
from events import V, PULL_L, PULL_S, ICT_L, ICT_S
from edgewise.strategies.expr import Evaluator
warnings.filterwarnings("ignore")
mk = pd.read_parquet(DATA / "market.parquet"); idx = mk.index; N = len(idx)
B = "btc > sma(btc, {n})"
lo, hi = "close < lo10", "close > hi10"
S = {  # name: tf, side, entry, stop distance, target R, exit rule, time stop in bars
    "donchian_v1": ("1d", 1, "close > hi20 and close > ema100", "3 * a14", 0, lo, 720),
    "donchian_v3": ("1d", 1, "close > hi20 and close > ema100 and btc > sma(btc, 200)", "1.5 * a14", 0, "close < lo10 or btc < sma(btc, 200)", 720),
    "squeeze": ("1d", 1, "highest(prev(squeeze(20), 1), 10) > 0 and close > hi20 and btc > sma(btc, 200)", "2.5 * a14", 0, lo, 60),
    "crash_v2": ("1d", 1, "zscore(close, 20) < -2 and cl > 0.4 and roc(close, 7) < -20", "close - low + 0.5 * a14", 0, "close >= mid", 20),
    "trend_pullback": ("1d", 1, "highest(close > hi20, 10) > 0 and close > ema100 and btc > sma(btc, 200) and lowest(low - ema(close, 10), 3) <= 0 and close > prev(high, 1)",
                       "close - lowest(low, 5) + 0.5 * a14", 0, "close < lo10 or btc < sma(btc, 200)", 720),
    "bear_breakdown": ("1d", -1, "close < lo20 and close < ema100 and btc < sma(btc, 200)", "3 * a14", 0, hi, 720),
    "bear_rally_fade": ("4h", -1, "r14 < 60 and prev(r14, 1) >= 60 and close < e200 and btc < sma(btc, 400)", "3 * a14", 2, "false", 30),
    "daypull_4h": ("4h", 1, "highest(close > prev(donchian_upper(120), 1), 60) > 0 and close > prev(donchian_lower(60), 1) and close > ema(close, 300) and btc > sma(btc, 1200) and crosses_above(close, e20)", "1.5 * a14", 3, "false", 12),
    "ema_pullback_L": ("4h", 1, PULL_L, "1.5 * a14", 2, "close < e50", 40), "ema_pullback_S": ("4h", -1, PULL_S, "1.5 * a14", 2, "close > e50", 40),
    "ict_v2_L": ("1h", 1, ICT_L, "close - lowest(low, 12) + 0.1 * a14", 2.5, "false", 48), "ict_v2_S": ("1h", -1, ICT_S, "highest(high, 12) - close + 0.1 * a14", 2.5, "false", 48),
    "ict_fvg": ("1h", 1, "highest(sweep_low(3), 12) > 0 and highest(bos_up(3), 6) > 0 and in_fvg_bull(15)", "close - swing_low(3) + 0.2 * a14", 2.5, "false", 48),
    "flush": ("1h", 1, "zscore(roc(close, 4), 168) < -2 and zscore(roc(btc, 4), 168) < -2 and a14 > 0.015 * close", "2 * a14", 2, "false", 24),
    "sweep_reclaim": ("1h", 1, "low < prev(lowest(low, 48), 1) and close > prev(lowest(low, 48), 1) and cl > 0.6 and a14 > 0.015 * close", "2 * a14", 2, "false", 24)}
rank = rank_daily()
bc = hourly("binance:BTCUSDT")["close"]


def run(key):
    h = hourly(key)
    if len(h) < 24 * 45 or not (rank[key] <= 250).any():
        return None
    O, Hi, Lo, C = (h[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    f = np.concatenate([[0], np.cumsum(funding(key).reindex(h.index).fillna(0).to_numpy(float))])
    rk = rank[key].reindex(h.index.floor("D") - pd.Timedelta(days=1)).to_numpy(); out = []
    hns = h.index.as_unit("ns").asi8
    for tf, n in (("1h", 1), ("4h", 4), ("1d", 24)):
        d = resample(h, tf); ev = Evaluator(d)
        ev.vars["btc"] = bc.reindex(d.index + pd.Timedelta(hours=n - 1)).ffill().set_axis(d.index)
        for k, v in V.items():
            ev.vars[k] = ev.eval(v)
        ev.vars["hi10"] = ev.eval("prev(donchian_upper(10), 1)")
        pos = np.searchsorted(hns, d.index.as_unit("ns").asi8 + n * 3_600_000_000_000)     # hour that opens after the signal bar
        for nm, (t, sd, en, st, tg, xx, ts) in S.items():
            if t != tf:
                continue
            sig = np.flatnonzero(ev.eval_bool(en).to_numpy()); dist = np.broadcast_to(np.asarray(ev.eval(st), float), len(d))
            exb = np.zeros(len(h) + 1, bool); q = pos[ev.eval_bool(xx).to_numpy()]; exb[q[q <= len(h)]] = True
            for orig in (1, 0):
                free = 0
                for i in sig:
                    e = pos[i]
                    if i < 30 or e < free or e >= len(h) - 1 or not rk[e] <= 250 or not dist[i] > 0:
                        continue
                    p, z = O[e], min(e + ts * n, len(h) - 1)
                    sl, tp = p - sd * dist[i], p + sd * tg * dist[i] if tg else None
                    a, b = Lo[e:z], Hi[e:z]
                    hs = (a <= sl) if sd > 0 else (b >= sl)
                    ht = ((b >= tp) if sd > 0 else (a <= tp)) if tg else np.zeros(len(a), bool)
                    j = [int(v.argmax()) + e if v.any() else 1 << 40 for v in (hs, ht)]
                    q = exb[e + 1:z + 1]; j.append(int(q.argmax()) + e + 1 if q.any() else z)
                    if j[2] <= min(j[:2]):
                        w, px, why = j[2], O[j[2]] if j[2] < len(h) - 1 else C[-1], "x"
                    elif (j[0] <= j[1]) if orig else (j[0] < j[1]):
                        w, px, why = j[0], (min(sl, O[j[0]]) if sd > 0 else max(sl, O[j[0]])) if j[0] > e else sl, "s"
                    else:
                        w, px, why = j[1], tp, "t"
                    if not orig and why == "s":
                        px = sl                                             # the mirror takes profit there with a limit, no better fill
                    free = w + 1
                    out.append((nm, orig, sd, h.index[e], h.index[w], px / p - 1, f[min(w, len(h) - 1) + 1] - f[e + 1], dist[i] / p, rk[e], why))
    x = pd.DataFrame(out, columns="rule orig side t0 t1 ret fund risk rank why".split()); x["key"] = key
    return x


if __name__ == "__main__":
    t = time.time(); keys = [k for k in rank.columns if (rank[k] <= 250).any()]
    x = pd.concat([v for k in keys if (v := run(k)) is not None and len(v)], ignore_index=True)
    x.to_parquet(DATA / "yaml_trades.parquet"); print(len(x), round(time.time() - t))
