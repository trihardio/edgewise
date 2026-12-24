"""The four daily long crypto files on Binance spot, coins as they were (pit_top100.json: the 100 most traded of each month, dead coins
included), 0.10% a side plus 2 bps (BTC, ETH and the other majors), 10 bps (alts) or 100 bps (memecoins). Then the same grid idea as IDX:
gates on BTC, exits that let winners run. trend-donchian-v7 needs hourly bars and runs in coin7.py."""
import itertools
import json
import time

from base import *  # noqa: F403
from lemma.backtest.batch import crypto_tier
from lemma.strategies import expr
from lemma.ta.indicators import atr

BV = ROOT / "data/cache/binance_vision"
STEMS = ["crypto-crash-rebound-v2", "crypto-squeeze-breakout", "crypto-trend-donchian-v3", "crypto-trend-donchian"]
START = "2018-06-01"


def coin_panel():
    mem = json.load(open(BV / "pit_top100.json")); names = sorted({c for v in mem.values() for c in v})
    fr = {}
    for c in names:
        f = BV / "spot_1d" / f"{c}.parquet"
        if f.exists():
            x = pd.read_parquet(f); x = x[(x.volume > 0) & (x.close > 0)]; x.index = pd.DatetimeIndex(x.index).tz_localize(None).normalize(); fr[c] = x[~x.index.duplicated()]
    idx = pd.date_range(min(v.index[0] for v in fr.values()), max(v.index[-1] for v in fr.values()))
    m = {q: pd.DataFrame({f"BINANCE:{c}": v[n] for c, v in fr.items()}).reindex(idx).astype("float64" if q in "OHLC" else "float32") for q, n in zip(("O", "H", "L", "C", "V", "QV"), ("open", "high", "low", "close", "volume", "quote_volume"))}
    m["R"] = m["C"]; m["val20"] = m.pop("QV").rolling(20, min_periods=5).median(); M = pd.DataFrame(False, idx, m["C"].columns)
    for mo, v in mem.items():
        k = [f"BINANCE:{c}" for c in v if f"BINANCE:{c}" in M]; r = (idx >= mo + "-01") & (idx < pd.Timestamp(mo + "-01") + pd.offsets.MonthBegin(1)); M.loc[r, k] = True
    m["liq"] = M & m["C"].notna(); print("coins", len(fr), "of", len(names), "missing", [c for c in names if c not in fr][:8], "ended early", sum(v.index[-1] < idx[-1] - pd.Timedelta("30D") for v in fr.values()), idx[0].date(), idx[-1].date(), flush=True)
    btc = pd.DataFrame({n: m[q]["BINANCE:BTCUSDT"] for n, q in zip(("open", "high", "low", "close", "volume"), "OHLCV")}).dropna(); btc.index = btc.index.tz_localize("UTC"); btc.attrs["symbol"] = "BINANCE:BTCUSDT"
    expr._btc_bars = lambda tf, start, end: btc
    slip = [{"majors": 2e-4, "alts": 1e-3}.get(crypto_tier(c), 1e-2) for c in m["C"].columns]; print("tiers", pd.Series(slip).value_counts().to_dict())
    return m, slip


def signals(m, T, stem):
    sp, n = spec_of(stem), m["C"].shape; e, x, d = np.zeros(n, bool), np.zeros(n, bool), np.full(n, np.nan, "float32")
    for j in T.k:
        df, k = bars(m, j); s = build_signals(sp, df); e[k, j], x[k, j], d[k, j] = s["long_entry"].to_numpy(bool), np.asarray(s["exit_long"], bool), s["stop_dist"].to_numpy(float)
    return dict(ent=e, xl=x, sd=d)


if __name__ == "__main__":
    m, slip = coin_panel(); T = Table(m, "coin", slip); C = m["C"].to_numpy(float); b = m["C"]["BINANCE:BTCUSDT"]
    reg = regime.label(b); L = {k: np.full(C.shape, np.nan) for k in ("a14", "a22", "h22", "ma50", "ma100", "mom")}
    for j in T.k:
        df, k = bars(m, j); c = df.close; L["a14"][k, j], L["a22"][k, j], L["h22"][k, j], L["ma50"][k, j], L["ma100"][k, j] = atr(df, 14), atr(df, 22), c.rolling(22).max(), c.rolling(50).mean(), c.rolling(100).mean(); L["mom"][k, j] = c / c.shift(30) - 1
    pct = pd.DataFrame(np.where(m["liq"], L["mom"], np.nan)).rank(axis=1, pct=True).to_numpy()
    bm = (b.pct_change().fillna(0))[START:]; print("BTC", stats(bm, 365), years(bm))
    GATE = {"none": np.ones(len(b), bool), "bull": (reg > 0).to_numpy(), "notbear": (reg >= 0).to_numpy(), "btc>50": (b > b.rolling(50).mean()).to_numpy(), "btc>200": (b > b.rolling(200).mean()).to_numpy()}
    with np.errstate(invalid="ignore"):
        EX = {"trail 3 atr22": (C < L["h22"] - 3 * L["a22"], 3), "trail 5 atr22": (C < L["h22"] - 5 * L["a22"], 4), "ma50": (C < L["ma50"], 4), "ma100": (C < L["ma100"], 5)}
    out, R, rng = {}, {}, np.random.default_rng(22); names = list(itertools.product(GATE, ["file"] + list(EX), [0, .8])); liq = m["liq"].to_numpy()
    for stem in STEMS:
        t0 = time.time(); sp = spec_of(stem); man = manage_of(sp); sig = signals(m, T, stem); wm = float(sp.risk.get("max_position_pct", 20)) / 100; kw = dict(start=START, wmax=wm, eq0=1e4)
        t = trades(T, sig, man); u = t[t.tin >= T.days.searchsorted(pd.Timestamp(START))]; s0, s = med(T, trades(T, sig, man, every=True), 9, **kw); s2 = med(T, trades(T, sig, man, cost=2., every=True), 3, **kw)[1]; per = (sig["ent"] & liq).sum(axis=1); ent = np.zeros_like(liq)
        for d in np.flatnonzero(per): c = np.flatnonzero(liq[d] & np.isfinite(sig["sd"][d])); ent[d, rng.choice(c, min(per[d], len(c)), replace=False)] = True
        r0 = med(T, trades(T, dict(sig, ent=ent), man, every=True), 5, **kw)[1]
        out[stem] = dict(trades=len(u), days=int(u.sig.nunique()), win=round(100 * float((u.ret > 0).mean()), 1), avgR=round(float(u.R.mean()), 3), avg=round(100 * float(u.ret.mean()), 2), held=round(float((u.tout - u.tin).mean()), 1), **stats(s, 365),
                         y22=stats(s["2022":], 365)["cagr"], sh22=stats(s["2022":], 365)["sh"], c2=stats(s2, 365)["cagr"], rnd=stats(r0, 365)["cagr"], years=years(s)); R[stem] = s
        print(stem, {k: v for k, v in out[stem].items() if k != "years"}, "\n   ", years(s), flush=True); plain = dict(man, tstop=None, soft=None, be=None, parts=[], locks=[], trail=None); g = []
        for gn, ex, q in names:
            gate = GATE[gn][:, None] & (pct >= q) if q else GATE[gn]
            t = trades(T, sig, man, gate, every=True) if ex == "file" else trades(T, sig, plain, gate, xl=EX[ex][0], sd=(EX[ex][1] * L["a14"]).astype("float32"), every=True)
            g.append(row(T, t, order=pct, **kw))
        np.savez_compressed(DATA / f"grid_{stem}.npz", r=np.array([o[0] for o in g]).T, n=[o[1] for o in g], win=[o[2] for o in g], R=[o[3] for o in g], avg=[o[4] for o in g], names=np.array([" | ".join(map(str, n)) for n in names])); print("   grid", len(names), round(time.time() - t0), "s", flush=True)
    pd.DataFrame(R).to_parquet(DATA / "base_coin.parquet"); json.dump(out, open(DATA / "base_coin.json", "w"))
