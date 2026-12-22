"""Truncation test: a strategy's signals and closed trades on bars[:k] must equal the full run's, for several k and symbols."""
import sys, warnings, hashlib; warnings.filterwarnings("ignore")
from pathlib import Path
H = Path(__file__).resolve().parent; REPO = H / "cache/repo"; sys.path.insert(0, str(REPO / "src_orig"))
import numpy as np, pandas as pd
from edgewise.backtest import batch, engine, pumps
from edgewise.data import market as mk
from edgewise.strategies.spec import load_spec
bad = n = 0
def cached(sym, tf, a, b):
    k = hashlib.md5(f"{sym}|{tf}|{a}|{b}".encode()).hexdigest()[:12]; return (mk.CACHE / f"{sym.replace(':','-')}_{tf}_{k}.csv").exists()
CASES = [(s, "swing", ["IDX:BBRI", "IDX:ANTM", "IDX:BRPT", "IDX:ESSA"], "2009-01-01", "2026-11-28") for s in
         ("idx-52w-high-hold-v10", "idx-52w-high-hold-alt-v4", "idx-calm-uptrend-v5", "idx-elliott-wave3-swing-v11", "idx-turtle-breakout-sweep", "idx-near-high-squeeze-release-momentum", "idx-foreign-accumulation", "idx-harmonic-prz-swing-v2")]
CASES += [("nasdaq-oversold-reversal", "swing", ["NASDAQ:AAPL", "NASDAQ:NVDA"], "2018-01-01", "2026-11-28"), ("crypto-trend-donchian-v3", "swing", ["BINANCE:SOLUSDT", "BINANCE:ETHUSDT"], "2018-01-01", "2026-11-27")]
CASES += [(s, "intraday", ["IDX:BBRI", "IDX:ANTM"], "2024-12-08", "2026-11-28") for s in ("idx-intraday-vwap-reclaim-v3", "idx-intraday-sweep-reclaim-v3", "idx-intraday-prior-day-high-break-v3", "idx-intraday-opening-range-break-v3")]
for slug, mode, syms, a, b in CASES:
    spec = load_spec(REPO / "strategies" / f"{slug}.yaml"); res = []
    for sym in syms:
        m = batch.market_of(sym); tf = batch.bar_tf(spec, mode, sym)
        if not cached(sym, tf, a, b): continue
        df = mk.load_ohlcv(sym, tf, a, b); per = 1 if tf == "1d" else batch.bars_per_day(df, batch.MARKETS[m]["tz"])
        s = batch.stock_spec(spec, mode, sym, None, pumps.filter_rules(m, per) if m != "crypto" else None)
        full = engine.run(s, df, sym); cols = [c for c in full.signals if full.signals[c].dtype == bool or c in ("stop_dist", "long_score")]
        for frac in (0.55, 0.7, 0.83, 0.94):
            k = int(len(df) * frac); cutdf = df.iloc[:k]; cutdf.attrs = df.attrs
            r = engine.run(s, cutdf, sym); n += 1
            x, y = r.signals[cols], full.signals[cols].iloc[:k]
            same = all((x[c].fillna(-1).to_numpy() == y[c].fillna(-1).to_numpy()).all() if x[c].dtype == bool else np.allclose(x[c].to_numpy(float), y[c].to_numpy(float), equal_nan=True) for c in cols)
            def key(t):
                if t.empty: return set()
                t = t[(t.reason != "end_of_data") & (t.exit_time < df.index[k - 1])]; return {(e, z, round(p, 6)) for e, z, p in zip(t.entry_time, t.exit_time, t.r)}
            ok = same and key(r.trades) == key(full.trades); bad += not ok; res.append(ok)
            if not ok: print("  MISMATCH", slug, sym, frac, [c for c in cols if not (x[c].fillna(-1).to_numpy() == y[c].fillna(-1).to_numpy()).all()][:5])
    print(slug, f"{sum(res)}/{len(res)} equal")
print("cuts", n, "mismatches", bad)
