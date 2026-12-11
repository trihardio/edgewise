"""Part B extension: the cache stops on 2026-11-27, the bot's empty checks were 2026-12-08/09. Fetch (read only, no cache
write: use_cache=False) the hourly bars of the live top-60 list from 2026-11-20, append what the cache lacks, and (1) count blockers
for 2026-11-30 .. 2026-12-10 and on 12-08 / 12-09, (2) check the live scan's 90-day-window evaluation against the
full-history evaluation. -> OUT/partb_live.json, OUT/live_bars/<CODE>.pkl"""
from __future__ import annotations

import json
import time

import numpy as np
import pandas as pd

import w1_common as w
from edgewise.brief import build
from edgewise.data.market import load_ohlcv

LAST = pd.Timestamp("2026-12-10 23:59", tz=w.TZ).tz_convert("UTC")


def live_list() -> list[str]:
    ctx = build.Context.load()
    v = ctx.f["value20"].iloc[-1].dropna()
    return list(v[v >= 1e9].sort_values(ascending=False).head(60).index)


def fetch(codes: list[str]) -> dict[str, pd.DataFrame]:
    d = w.OUT / "live_bars"
    d.mkdir(exist_ok=True)
    out = {}
    for c in codes:
        f = d / f"{c}.pkl"
        if f.exists():
            out[c] = pd.read_pickle(f)
            continue
        fresh = load_ohlcv(f"IDX:{c}", "1h", start="2026-11-20", use_cache=False)
        fresh = fresh[fresh.index <= LAST]
        fresh.to_pickle(f)
        out[c] = fresh
        time.sleep(1.0)
    return out


def merged(code: str, fresh: pd.DataFrame) -> pd.DataFrame:
    base = w.bars("design", code)
    add = fresh[fresh.index > base.index[-1]]
    df = pd.concat([base, add])
    df.attrs["symbol"] = f"IDX:{code}"
    return df


def main() -> None:
    codes = live_list()
    fresh = fetch(codes)
    res: dict = {"codes": codes, "per_strategy": {}}
    sess_all = None
    rows = {s: [] for s in w.STRATS}
    fid = {s: {"pairs": 0, "cond_mismatch": 0, "entry_mismatch": 0, "nan_ema350_or_rank": 0} for s in w.STRATS}
    for c in codes:
        df = merged(c, fresh[c])
        if len(df) < w.batch.MIN_BARS:
            continue
        loc = df.index.tz_convert(w.TZ)
        day = loc.normalize().tz_localize(None)
        last_of_day = pd.Series(np.arange(len(df)), index=df.index).groupby(day).last()
        sess = last_of_day.index[-15:]
        for s in w.STRATS:
            spec = w.spec_of(s)
            ss, _ = w.stock_run_spec(spec, df, c)
            sig = w.base_signals(ss, df)
            nr = len(spec.long.rules)
            M = np.column_stack([sig[f"long_rule::{k}"].to_numpy(bool) for k in range(nr)]
                                + [sig["long_score"].to_numpy(float) >= spec.long.min_score])
            rows[s].append(pd.DataFrame(M, columns=[*(f"r{k}" for k in range(nr)), "conf"]).assign(
                code=c, day=day, hour=loc.hour, entry=sig["long_entry"].to_numpy(bool)))
            for d in sess:  # the live scan's view at the last bar of a session: the last 90 calendar days of bars
                i = int(last_of_day[d])
                win = df[(df.index > df.index[i] - pd.Timedelta(days=90)) & (df.index <= df.index[i])]
                win.attrs["symbol"] = f"IDX:{c}"
                ss2, _ = w.stock_run_spec(spec, win, c)
                sg = w.base_signals(ss2, win)
                m2 = np.array([bool(sg[f"long_rule::{k}"].iloc[-1]) for k in range(nr)] + [bool(sg["long_score"].iloc[-1] >= spec.long.min_score)])
                fid[s]["pairs"] += 1
                fid[s]["cond_mismatch"] += int((m2 != M[i]).any())
                fid[s]["entry_mismatch"] += int(bool(sg["long_entry"].iloc[-1]) != bool(sig["long_entry"].iloc[i]))
                fid[s]["nan_ema350_or_rank"] += int(not np.isfinite(sg["stop_dist"].iloc[-1]))
    for s in w.STRATS:
        spec = w.spec_of(s)
        names = [*spec.long.rules, f"confluence score >= {spec.long.min_score}"]
        df = pd.concat(rows[s], ignore_index=True)
        cols = [c for c in df.columns if (c.startswith("r") and c[1:].isdigit()) or c == "conf"]
        out = {"fidelity_90d": fid[s]}
        for label, sel in (("nov30_dec10", (df.day >= "2026-11-30")), ("dec08", df.day == "2026-12-08"), ("dec09", df.day == "2026-12-09")):
            L = df[sel]
            M = L[cols].to_numpy(bool)
            sole = [int((np.delete(M, j, axis=1).all(1) & ~M[:, j]).sum()) for j in range(M.shape[1])]
            out[label] = {"bars": len(L), "signals": int(L.entry.sum()),
                          "share_true_pct": [round(100 * float(x), 1) for x in M.mean(0)], "sole_blocker_bars": sole,
                          "funnel": [int(x) for x in np.cumprod(M, axis=1).sum(0)]}
        out["names"] = names
        res["per_strategy"][s] = out
        print(s, {k: (v["bars"], v["signals"]) for k, v in out.items() if k != "names" and k != "fidelity_90d"}, fid[s], flush=True)
    json.dump(res, open(w.OUT / "partb_live.json", "w"), indent=1)


if __name__ == "__main__":
    main()
