"""Rerun a saved stock batch inside the scratch copy (cache/repo) with every trade kept: python run_batch.py <slug> [opts].

--costs tick|bps10  one IDX tick a side (config today) or the flat 10 bps the saved grades were made with
--old-rules         drop the regime() rule added 2026-12-13, so the rules are the ones the saved job ran
--src src|src_orig  which copy of the package to import
Writes cache/runs/<slug>__<tag>.parquet: one row per trade, x = 1 or 2 (cost multiple), with the stock's own 70/30 cut.
"""
import argparse, sys, time, warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

warnings.filterwarnings("ignore")
A = argparse.ArgumentParser()
A.add_argument("slug"); A.add_argument("--costs", default="tick"); A.add_argument("--old-rules", action="store_true")
A.add_argument("--src", default="src_orig"); A.add_argument("--start"); A.add_argument("--end"); A.add_argument("--uni", default="")
a = A.parse_args()
HERE = Path(__file__).resolve().parent
REPO = HERE / "cache" / "repo"
sys.path.insert(0, str(REPO / a.src))

import json
import pandas as pd


def newest(slug):
    js = []
    for p in (REPO / "data/results/batch").glob("*.json"):
        j = json.loads(p.read_text())
        if j.get("status") == "done" and (j.get("detail") or {}).get("gates") and j["universe"] != "custom" \
                and j["spec"] == f"strategies/{slug}.yaml" and a.uni in j["universe"]:
            js.append(j)
    return max(js, key=lambda j: j["started"])


def one(args):
    slug, sym, mode, start, end, oos, filt = args
    import dataclasses
    from edgewise.backtest import batch, engine, metrics, pumps
    from edgewise.data import market as mk
    from edgewise.strategies.spec import load_spec
    import hashlib
    spec = load_spec(REPO / "strategies" / f"{slug}.yaml")
    if a.old_rules and spec.long:
        spec.long.rules = [r for r in spec.long.rules if not r.startswith("regime(")]
    m = batch.market_of(sym)
    tf = batch.bar_tf(spec, mode, sym)
    flag = "|t" if sym.startswith("BINANCE") and sym.endswith(".P") else ""
    key = hashlib.md5(f"{sym}|{tf}|{start}|{end}{flag}".encode()).hexdigest()[:12]
    if not (mk.CACHE / f"{sym.replace(':', '-')}_{tf}_{key}.csv").exists():
        return sym, "not cached", None
    try:
        df = mk.load_ohlcv(sym, tf, start, end)
        if len(df) < batch.MIN_BARS:
            return sym, "short", None
        per = 1 if tf == "1d" else batch.bars_per_day(df, batch.MARKETS[m]["tz"])
        cap, soft = ((int(batch.MODES[mode][k]) * per if batch.MODES[mode][k] else None) for k in ("cap_days", "soft_days"))
        s = batch.stock_spec(spec, mode, sym, cap, pumps.filter_rules(m, per) if filt == "clean" else None, soft)
        c = engine.Costs.from_spec(s)
        if a.costs == "bps10":
            c = dataclasses.replace(c, slippage_ticks=0.0)
        out = []
        for x in (1, 2):
            r = engine.run(s, df, sym, costs=c.scaled(float(x)))
            t = r.trades
            if t.empty:
                continue
            _, _, cut = metrics.split_is_oos(t, r.equity, oos)
            pos = df.index.get_indexer(t["entry_time"])
            prev = df["close"].shift(1).to_numpy()[pos]
            xp = df.index.get_indexer(t["exit_time"])
            t = t.assign(symbol=sym, x=x, cut=cut, prev_close=prev, e_open=df["open"].to_numpy()[pos], e_high=df["high"].to_numpy()[pos],
                         e_low=df["low"].to_numpy()[pos], x_open=df["open"].to_numpy()[xp], x_high=df["high"].to_numpy()[xp],
                         x_low=df["low"].to_numpy()[xp], x_prev=df["close"].shift(1).to_numpy()[xp], tf=tf)
            out.append(t.drop(columns=[k for k in t if k.startswith("bars_")]))
        return sym, "ok", pd.concat(out) if out else None
    except Exception as e:  # noqa: BLE001
        return sym, f"error {type(e).__name__}: {e}"[:200], None


if __name__ == "__main__":
    t0 = time.time()
    j = newest(a.slug)
    from edgewise.backtest import pumps
    skip = pumps.reviewed(j["market"]) if j.get("filter") == "clean" else {}
    jobs = [(a.slug, r["symbol"], j["mode"], a.start or j["start"], a.end or j["end"], j["oos"], j["filter"]) for r in j["rows"]
            if r["symbol"] not in skip]
    with ProcessPoolExecutor(3) as ex:
        res = list(ex.map(one, jobs, chunksize=12))
    why = pd.Series([w for _, w, _ in res]).value_counts().to_dict()
    df = pd.concat([d for _, _, d in res if d is not None], ignore_index=True)
    tag = f"{a.costs}{'_old' if a.old_rules else ''}{'' if a.src == 'src_orig' else '_' + a.src}{'_' + a.start if a.start else ''}"
    out = HERE / "cache" / "runs" / f"{a.slug}__{tag}.parquet"
    out.parent.mkdir(exist_ok=True)
    df.to_parquet(out)
    o = df[(df.x == 1) & (df.entry_time >= df.cut)]
    print(a.slug, tag, "job", j["job_id"], why, "OOS n", len(o), "exp", round(o.r.mean(), 3), "saved n/exp",
          j["detail"]["stats"]["oos"]["trades"], j["detail"]["stats"]["oos"]["expectancy_r"], f"{time.time()-t0:.0f}s", flush=True)
