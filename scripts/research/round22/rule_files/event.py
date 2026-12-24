"""The crypto files the daily walker cannot run, through the app's own engine: event.py delist | listing | ict | v7.
Perps 0.05% a side plus 10 bps (2 bps majors), real funding for the two short rules (Binance archive), 0.01% per 8 hours flat for ICT."""
import json

from base import *  # noqa: F403
from lemma.backtest import engine
from lemma.data import binance_notices as bn
from lemma.strategies import expr
from lemma.strategies.spec import StrategySpec

BV = ROOT / "data/cache/binance_vision"
MAJ = ["BTC", "ETH", "SOL", "BNB", "XRP"]


def hours(c, tf="1h", kind="perp_1h"):
    x = pd.read_parquet(BV / kind / f"{c}.parquet"); x.index = pd.DatetimeIndex(x.index).tz_convert("UTC").as_unit("ns"); x = x[~x.index.duplicated()][["open", "high", "low", "close", "volume"]].astype(float); x = x[x.close > 0]
    if tf == "1d": x = x.resample("1D").agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna()
    x.attrs["symbol"] = f"BINANCE:{c}.P" if kind.startswith("perp") else f"BINANCE:{c}"; return x


def paid(c, a, b):
    """Funding a short receives between two times, as a fraction of the position."""
    for d in ("funding_archive", "funding"):
        f = BV / d / f"{c}.parquet"
        if f.exists():
            q = pd.read_parquet(f); t = pd.DatetimeIndex(q.index).tz_convert("UTC").as_unit("ns"); w = q.rate.to_numpy()[(t > a) & (t <= b)]
            if len(w): return float(w.sum()), len(w)
    return 0., 0


def book(tr, px, risk, wmax):
    """Daily returns of one account from single trades: weight = risk / stop distance, at most wmax; marked at each UTC close."""
    r = pd.Series(0., pd.date_range(tr.entry_time.min().normalize(), tr.exit_time.max().normalize(), tz="UTC"))
    for t in tr.itertuples():
        w = min(risk / t.dist, wmax); s = -1 if t.side == "short" else 1; c = px[t.c].close.resample("1D").last(); c = c[(c.index >= t.entry_time.normalize()) & (c.index < t.exit_time.normalize())]
        path = np.append(s * (c / t.entry - 1).to_numpy(), t.ret); days = list(c.index) + [t.exit_time.normalize()]
        for d, v in zip(days, np.diff(np.append(0., path))): r[d] += w * v
    return r


def report(name, tr, px, risk, wmax, start):
    s = book(tr, px, risk, wmax)[start:]; g = tr.groupby(tr.entry_time.dt.normalize()).ret.mean()
    o = dict(trades=len(tr), days=len(g), win=round(100 * float((tr.ret > 0).mean()), 1), avgR=round(float((tr.ret / tr.dist).mean()), 3), avg=round(100 * float(tr.ret.mean()), 2), t_day=round(float(g.mean() / g.std() * len(g) ** .5), 2), fund=round(100 * float(tr.fund.mean()), 2),
             no5=round(100 * float(g.drop(g.nlargest(5).index).mean()), 2), **stats(s, 365), y22=stats(s["2022":], 365)["cagr"], years=years(s)); print(name, o, flush=True); return o, s


def run_short(stem, cut, px, changes, cost=1.):
    raw = copy.deepcopy(spec_of(stem).raw); raw["exit"].update(changes); sp = StrategySpec.from_dict(raw) if hasattr(StrategySpec, "from_dict") else load(raw); rows = []
    for c, a, b in cut:
        df = px[c][a:b]; df.attrs["symbol"] = f"BINANCE:{c}.P"
        if len(df) < 30: continue
        t = engine.run(sp, df, f"BINANCE:{c}.P", costs=Costs(.05 * cost, .05 * cost, 10. * cost, 0., 1e-9)).trades
        if len(t): rows.append(t.assign(c=c))
    t = pd.concat(rows, ignore_index=True); t["dist"] = (t.stop - t.entry).abs() / t.entry; f = [paid(r.c, r.entry_time, r.exit_time) for r in t.itertuples()]; t["fund"] = [x[0] for x in f]; t["nf"] = [x[1] for x in f]
    t["ret"] = t.pnl / (t.entry * t.qty) + t.fund; return t


def load(raw):
    f = DATA / "_tmp.yaml"; import yaml; f.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8"); return load_spec(f)


if __name__ == "__main__":
    what = sys.argv[1]; out, R = {}, {}; perps = {p.stem for p in (BV / "perp_1h").glob("*.parquet")}
    if what == "delist":
        stem = "crypto-delisting-notice-short"; N = bn.delistings(fetch=False); cut = []
        for c in sorted(perps):
            for u in sorted({v for k in (c, bn.coin(c)) for v in N.get(k, [])}): w = pd.Timestamp(u, unit="s", tz="UTC"); cut.append((c, w - pd.Timedelta("40D"), w + pd.Timedelta("45D")))
        px = {c: hours(c) for c in {x[0] for x in cut}}; cut = [x for x in cut if px[x[0]].index[-1] > x[1] + pd.Timedelta("41D")]; print("notices with perp bars", len(cut), "coins", len(px)); C = "2 * notice_atr(24)"
        for nm, ch in [("file", {})] + [(f"stop {k}, {h} h", {"stop": {"type": "expr", "value": f"{k} * notice_atr(24)"}, "time_stop_bars": h}) for k in (2, 5, 10) for h in (24, 72, 168, 336)]:
            t = run_short(stem, cut, px, ch).drop_duplicates(["c", "entry_time"]); out[nm], R[nm] = report(nm, t, px, .005, .5, "2022-03-01")
        t = run_short(stem, cut, px, {}, 2.).drop_duplicates(["c", "entry_time"]); out["file 2x"], _ = report("file, double costs", t, px, .005, .5, "2022-03-01")
    if what == "listing":
        stem = "crypto-listing-decay-short"; first = {}
        for p in (BV / "spot_1d").glob("*.parquet"): x = pd.read_parquet(p, columns=["close"]); first[bn.coin(p.stem)] = pd.DatetimeIndex(x.index)[0]
        first = {k: (v.tz_convert("UTC") if v.tzinfo else v.tz_localize("UTC")).normalize() for k, v in first.items()}
        expr._listing_age = lambda df: pd.Series((df.index.normalize() - first[bn.coin(df.attrs["symbol"].split(":")[1][:-2])]).days.astype(float) if bn.coin(df.attrs["symbol"].split(":")[1][:-2]) in first else np.nan, df.index)
        px = {c: hours(c, "1d") for c in perps if bn.coin(c) in first and first[bn.coin(c)] > pd.Timestamp("2019-12-01", tz="UTC")}; cut = [(c, first[bn.coin(c)] - pd.Timedelta("5D"), first[bn.coin(c)] + pd.Timedelta("200D")) for c in sorted(px)]; print("coins", len(cut), "of", len(perps), "perps")
        for nm, ch in [("file", {})] + [(f"{k}, {h} days", {"target": {"type": "none"}, "manage": m_, "time_stop_bars": h}) for k, m_ in (("no target, half at 1R", {"partials": [{"at_r": 1, "pct": 50}], "breakeven_at_r": 1}), ("no target, plain", {})) for h in (60, 120)] + [("stop 30%, 60 days", {"stop": {"type": "percent", "value": 30}, "target": {"type": "none"}, "manage": {}})]:
            t = run_short(stem, cut, px, ch); out[nm], R[nm] = report(nm, t, px, .01, .2, "2021-01-01")
        out["file 2x"], _ = report("file, double costs", run_short(stem, cut, px, {}, 2.), px, .01, .2, "2021-01-01")
    if what == "ict":
        coins = [c + "USDT" for c in MAJ + ["DOGE", "ADA", "AVAX", "LINK", "LTC", "EOS", "LUNA", "FTT", "TRX", "BCH"] if c + "USDT" in perps]; print("coins", coins)
        for v in ("v2", "v3", "v4", "v5"):
            sp = spec_of(f"ict-sweep-cisd-poi-{v}"); E, tr = [], []
            for c in coins:
                df = hours(c)["2021-06-01":]
                if len(df) < 2000: continue
                r = engine.run(sp, df, f"BINANCE:{c}.P", costs=Costs(.05, .05, 2. if c[:-4] in MAJ else 10., 0., .01)); E.append((r.equity / 1e4).resample("1D").last().pct_change().rename(c)); tr.append(r.trades.assign(c=c)); print("  ", v, c, len(r.trades), round(float(r.trades.r.mean()), 3), flush=True)
            t = pd.concat(tr); s = pd.concat(E, axis=1)["2022-01-01":].mean(axis=1).fillna(0); g = t.groupby(t.entry_time.dt.normalize()).r.mean(); cost = float(((t.pnl / (t.entry * t.qty))).mean())
            out[v] = dict(trades=len(t), days=len(g), win=round(100 * float((t.r > 0).mean()), 1), avgR=round(float(t.r.mean()), 3), avg=round(100 * cost, 3), t_day=round(float(g.mean() / g.std() * len(g) ** .5), 2), btcR=round(float(t[t.c == "BTCUSDT"].r.mean()), 3), **stats(s, 365), years=years(s)); R[v] = s; print(v, out[v], flush=True)
    if what == "v7":
        mem = json.load(open(BV / "pit_top100.json")); sp = spec_of("crypto-trend-donchian-v7"); names = sorted({c for v in mem.values() for c in v}); btc = hours("BTCUSDT", "1d", "spot_1h"); expr._btc_bars = lambda tf, a, b: btc; real = engine.build_signals; rows, miss, px = [], 0, {}
        for c in names:
            if not (BV / "spot_1h" / f"{c}.parquet").exists(): miss += 1; continue
            h = hours(c, "1h", "spot_1h"); df = h.resample("1D").agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna(); df.attrs["symbol"] = f"BINANCE:{c}"
            if len(df) < 120: continue
            ok = np.array([c in mem.get(f"{d:%Y-%m}", ()) for d in df.index])
            def gated(s_, d_, ok=ok): q = real(s_, d_); q["long_entry"] = q["long_entry"].to_numpy(bool) & ok; return q
            engine.build_signals = lambda s_, d_: gated(s_, d_) if len(d_) == len(ok) and "confirm" in (s_.raw.get("entry") or {}) else real(s_, d_)
            t = engine.run(sp, df, f"BINANCE:{c}", costs=Costs(.1, .1, 2. if c[:-4] in MAJ else 10., 0.), ltf=h).trades
            if len(t): rows.append(t.assign(c=c)); px[c] = df
        t = pd.concat(rows, ignore_index=True); t["dist"] = (t.stop - t.entry).abs() / t.entry; t["ret"] = t.pnl / (t.entry * t.qty); t["fund"] = 0.; print("coins without hourly bars", miss, "of", len(names)); out["file"], R["file"] = report("v7", t, px, .0015, .2, "2018-06-01")
    pd.DataFrame(R).to_parquet(DATA / f"base_{what}.parquet"); json.dump(out, open(DATA / f"base_{what}.json", "w"), default=str)
