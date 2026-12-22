"""Fire every D/F crypto rule (YAMLs, examples, old round specs, ledger ideas) on every coin, dead ones too.
One row per fresh signal (rule true now, false on the bar before): forward long returns from the next open, gross."""
import sys, time, warnings
from common import *
from edgewise.strategies.expr import Evaluator
warnings.filterwarnings("ignore")
H = [4, 24, 72, 168, 336, 720]
V = {"cl": "(close - low) / (high - low)", "hi20": "prev(donchian_upper(20), 1)", "lo20": "prev(donchian_lower(20), 1)",
     "lo10": "prev(donchian_lower(10), 1)", "ema100": "ema(close, 100)", "e20": "ema(close, 20)", "e50": "ema(close, 50)",
     "e200": "ema(close, 200)", "r14": "rsi(close, 14)", "mid": "sma(close, 20)", "a14": "atr(14)"}
PULL_L = "close > e200 and e20 > e50 and low <= e20 and close > e20 and close > open"
PULL_S = "close < e200 and e20 < e50 and high >= e20 and close < e20 and close < open"
ICT_L = "highest(sweep_low(3), 12) > 0 and highest(cisd_bull(2), 6) > 0 and poi_bull(3)"
ICT_S = "highest(sweep_high(3), 12) > 0 and highest(cisd_bear(2), 6) > 0 and poi_bear(3)"
GEN = {  # rule: (side, expression), run on every timeframe
    "donch20_L": (1, "close > hi20 and close > ema100"), "donch20_S": (-1, "close < lo20 and close < ema100"),
    "squeeze_L": (1, "highest(prev(squeeze(20), 1), 10) > 0 and close > hi20"),
    "squeeze_S": (-1, "highest(prev(squeeze(20), 1), 10) > 0 and close < lo20"),
    "pull_L": (1, PULL_L), "pull_S": (-1, PULL_S), "ict_L": (1, ICT_L), "ict_S": (-1, ICT_S),
    "supert_L": (1, "supertrend_dir(10, 3) > 0"), "supert_S": (-1, "supertrend_dir(10, 3) < 0"),
    "macd_L": (1, "crosses_above(macd(close), macd_signal(close))"), "macd_S": (-1, "crosses_below(macd(close), macd_signal(close))"),
    "rsi2_L": (1, "rsi(close, 2) < 5 and close > e200"), "rsi2_S": (-1, "rsi(close, 2) > 95 and close < e200"),
    "retest_L": (1, "breakout_retest_bull()"), "retest_S": (-1, "breakout_retest_bear()"),
    "volspike_L": (1, "zscore(roc(close, 1), 100) > 3 and rvol(20) > 3"), "volspike_S": (-1, "zscore(roc(close, 1), 100) < -3 and rvol(20) > 3")}
ONLY = {"1d": {"crash_L": (1, "zscore(close, 20) < -2 and cl > 0.4 and roc(close, 7) < -20"), "blowoff_S": (-1, "zscore(close, 20) > 2 and cl < 0.6 and roc(close, 7) > 20"),
               "donpull_L": (1, "highest(close > hi20, 10) > 0 and close > ema100 and lowest(low - ema(close, 10), 3) <= 0 and close > prev(high, 1)")},
        "4h": {"rallyfade_S": (-1, "r14 < 60 and prev(r14, 1) >= 60 and close < e200"),
               "daypull_L": (1, "highest(close > prev(donchian_upper(120), 1), 60) > 0 and close > prev(donchian_lower(60), 1) and close > ema(close, 300) and crosses_above(close, e20)")},
        "1h": {"flush_L": (1, "zscore(roc(close, 4), 168) < -2 and a14 > 0.015 * close"), "pump_S": (-1, "zscore(roc(close, 4), 168) > 2 and a14 > 0.015 * close"),
               "swp48_L": (1, "low < prev(lowest(low, 48), 1) and close > prev(lowest(low, 48), 1) and cl > 0.6"),
               "swp48_S": (-1, "high > prev(highest(high, 48), 1) and close < prev(highest(high, 48), 1) and cl < 0.4"),
               "hi24_L": (1, "close > prev(highest(high, 24), 1)"), "lo24_S": (-1, "close < prev(lowest(low, 24), 1)"),
               "vwap_L": (1, "crosses_above(close, vwap(24))"), "vwap_S": (-1, "crosses_below(close, vwap(24))"),
               "fvg_L": (1, "highest(sweep_low(3), 12) > 0 and highest(bos_up(3), 6) > 0 and in_fvg_bull(15)")}}
mk = pd.read_parquet(DATA / "market.parquet")
CM, CB = np.concatenate([[0], np.log1p(mk["mkt"]).cumsum()]), np.concatenate([[0], np.log1p(mk["btc"]).cumsum()])
T0 = mk.index[0].value
rank = rank_daily()


def run(key, verbose=False):
    h = hourly(key)
    if len(h) < 24 * 45 or not (rank[key] <= 250).any():
        return None
    idx = mk.index
    o = h["open"].reindex(idx).to_numpy(float); c = h["close"].reindex(idx).to_numpy(float)
    last = np.flatnonzero(np.isfinite(c))[-1]
    px = pd.Series(o).ffill().to_numpy().copy(); px[last + 1:] = c[last]      # a dead coin is held to its last close
    f = funding(key).reindex(idx).fillna(0).to_numpy(float)
    cf = np.concatenate([[0], np.cumsum(f)])                           # cf[i+1] = stamps up to and including hour i
    out = []
    for tf, n in (("1h", 1), ("4h", 4), ("1d", 24)):
        d = resample(h, tf)
        ev = Evaluator(d)
        for k, x in V.items():
            ev.vars[k] = ev.eval(x)
        for nm, (sd, x) in {**GEN, **ONLY[tf]}.items():
            t = time.time()
            b = ev.eval_bool(x).to_numpy()
            if verbose:
                print(tf, nm, b.sum(), round(time.time() - t, 2))
            i = np.flatnonzero(b & ~np.concatenate([[True], b[:-1]]))
            i = i[i >= 100 if tf != "1d" else i >= 30]
            e = (d.index[i].as_unit("ns").asi8 - T0) // 3_600_000_000_000 + n    # hour whose open fills the order
            e = e[(e < last) & (e < len(idx) - 1)]
            if len(e):
                out.append(pd.DataFrame({"rule": f"{tf}:{nm}", "side": np.int8(sd), "e": e.astype(np.int32)} | {
                    f"r{q}": (px[np.minimum(e + q, len(idx) - 1)] / px[e] - 1).astype(np.float32) for q in H} | {
                    f"f{q}": (cf[np.minimum(e + q, len(idx) - 1) + 1] - cf[e + 1]).astype(np.float32) for q in H}))
    if not out:
        return None
    x = pd.concat(out)
    t = idx[x["e"]]
    x["rank"] = rank[key].reindex(t.floor("D") - pd.Timedelta(days=1)).to_numpy(np.float32)
    x = x[x["rank"] <= 250]
    for q in H:
        j = np.minimum(x["e"] + q, len(idx) - 1)
        x[f"m{q}"] = np.expm1(CM[j] - CM[x["e"]]).astype(np.float32)
        x.loc[x["e"] + q > len(idx) - 1, f"r{q}"] = np.nan
    x["key"] = key
    return x


if __name__ == "__main__":
    if len(sys.argv) > 1:
        t = time.time(); x = run(sys.argv[1], True); print(len(x), time.time() - t); sys.exit()
    P = DATA / "ev"; P.mkdir(exist_ok=True)
    keys = [k for k in rank.columns if (rank[k] <= 250).any()]
    s, m = map(int, __import__("os").environ.get("PART", "0/1").split("/"))
    for k in keys[s::m]:
        p = P / (k.replace(":", "_") + ".parquet")
        if p.exists():
            continue
        x = run(k)
        if x is not None:
            x.to_parquet(p)
    print("done", len(keys))
