"""Round 8, topic signal-ranking (IDX daily, long only), DESIGN SET ONLY (entries 2018-01-01 .. 2026-11-27).

Question: the paper account (batch.demo_account: Rp 100 M, 1% risk a trade, 20% max position, 5% max open risk, the
60% IDX bucket) takes same-day entries in symbol order and skips what does not fit. Does WHICH same-day signal goes
first matter? H-R1: a key known at the signal bar's close (K1-K5 below) orders them better than chance. H-R2: one
account running several strategies (never two positions in one stock) beats the best one alone.

Trades: scripts/research/idx_round7_specs/confirm/all/<stem>--P.json (round 7 parents). Holdout rows (t["h"], entries
before 2018-01-01) are dropped the moment a file is read, before anything is computed (`design`).
Order is applied without editing src/: demo_account sorts by (entry_time, symbol) and reads `symbol` nowhere else, so
each trade's symbol is relabelled "<rank in its day>|<symbol>"; `test` proves an identity relabel reproduces the plain
run and that the replica `account` (needed for skip reasons and the H-R2 one-stock rule) equals demo_account.

  .venv/bin/python scripts/research/round8/signal-ranking/rank.py test | lever | keys | attack | sets
Outputs: data/results/research/round8/signal-ranking/
"""
from __future__ import annotations

import copy
import json
import random
import statistics as st
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import idx_round6_harness as h6
from idx_round7_variants import PARENTS

from edgewise.backtest import batch
from edgewise.ta import indicators as ind

SAVED = HERE.parents[1] / "idx_round7_specs" / "confirm" / "all"
OUT = h6.ROOT / "data" / "results" / "research" / "round8" / "signal-ranking"
SHORT = dict(zip(PARENTS, ["v8", "Alt v3", "Calm v4", "Elliott v11", "Foreign acc", "Squeeze", "Turtle sweep"], strict=True))
YEARS = list(range(2018, 2027))
N, SEED = 200, 7
# (name, +1 = higher value first); every key reads the signal bar (the bar before the entry open) and bars before it
KEYS = [("K1 126d return", 1), ("K2 rel volume", 1), ("K3 ATR/close", -1), ("K4 20d median value", 1),
        ("K5 close/252d high", 1)]
SETS = {"v8+Alt v3": PARENTS[:2], "v8+Alt v3+Calm v4": PARENTS[:3], "all seven": PARENTS}
RISK = yaml.safe_load((h6.ROOT / "config" / "risk.yaml").read_text(encoding="utf-8"))
REASONS = ["1% risk < 1 lot", "open-risk cap", "position cap", "cash (bucket)"]


def design(stem: str) -> list[dict]:
    """Design rows only: holdout rows are filtered as the file is read."""
    return [t for t in json.loads((SAVED / f"{stem}--P.json").read_text()) if not t["h"]]


def year(t: dict) -> int:
    return datetime.fromtimestamp(t["entry_time"], UTC).year  # bars are stamped 00:00 UTC on the session date


# ── keys ─────────────────────────────────────────────────────
def key_table(df) -> np.ndarray:
    """K1..K5 for every bar, each from that bar and earlier bars only (rolling windows end at the bar)."""
    c, v, h = df["close"], df["volume"], df["high"]
    return np.column_stack([
        (c / c.shift(126) - 1).to_numpy(),
        (v / v.shift(1).rolling(20, min_periods=20).mean()).to_numpy(),  # signal-day volume / the 20 sessions before
        (ind.atr(df, 14) / c).to_numpy(),
        (c * v).rolling(20, min_periods=20).median().to_numpy(),
        (c / h.rolling(252, min_periods=252).max()).to_numpy()])


def keyed() -> dict[str, list[dict]]:
    """Design trades of every parent with keys `k` at the signal bar and traded value of the entry day (cached)."""
    f = OUT / "keyed_trades.json"
    if f.exists():
        return json.loads(f.read_text())
    out = {s: design(s) for s in PARENTS}
    by: dict[str, list[dict]] = defaultdict(list)
    for ts in out.values():
        for t in ts:
            by[t["symbol"]].append(t)
    for sym, g in by.items():
        df = h6.bars(sym)
        tix = df.index.as_unit("s").astype("int64").to_numpy()
        kt, val = key_table(df), (df["close"] * df["volume"]).to_numpy()
        for t in g:
            i = int(tix.searchsorted(t["entry_time"]))
            assert 1 <= i < len(tix) and tix[i] == t["entry_time"], (sym, t["entry_time"])
            t["k"] = [float(x) for x in kt[i - 1]]
            t["open"], t["val_entry"] = float(df["open"].iat[i]), float(val[i])
    f.write_text(json.dumps(out))
    return out


# ── orders and accounts ──────────────────────────────────────
def ordered(ts: list[dict], rank) -> list[dict]:
    """Relabel symbols so demo_account's (entry_time, symbol) sort follows `rank` inside each day (lowest first)."""
    by: dict[int, list[dict]] = defaultdict(list)
    for t in ts:
        by[t["entry_time"]].append(t)
    return [{**t, "symbol": f"{r:04d}|{t['symbol']}", "real": t["symbol"]}
            for day in by.values() for r, t in enumerate(sorted(day, key=rank))]


def by_key(j: int, rev: bool = False):
    s = KEYS[j][1] * (-1 if rev else 1)
    return lambda t: (np.isnan(t["k"][j]), 0.0 if np.isnan(t["k"][j]) else -s * t["k"][j], t["symbol"])  # unknown last


def acct(ts: list[dict]) -> dict:
    return batch.demo_account(ts, batch.IDX_EQUITY, 100, "idx")


def account(trades: list[dict], risk: dict | None = None, block: bool = False) -> dict:
    """batch.demo_account step for step (`test` proves equal results), plus why each skipped entry did not fit (the
    smallest of the four size limits), entries cut below 1% risk, positions taken, the time-weighted open risk, and
    with block=True the H-R2 rule: no entry in a stock already held past this open (by any strategy)."""
    risk = risk or RISK
    acc, pos, b = risk.get("account", {}), risk.get("position", {}), risk.get("buckets", {})
    risk_frac, max_open = float(acc.get("risk_per_trade_pct", 1.0)) / 100, float(acc.get("max_open_risk_pct", 100)) / 100
    max_pos, bucket = float(pos.get("max_position_pct", 100)) / 100, float(b.get("idx_stocks", 100)) / 100
    ts = sorted((t for t in trades if t.get("stop") is not None and t["entry"] != t["stop"]),
                key=lambda t: (t["entry_time"], t["symbol"]))
    eq0 = balance = peak = float(batch.IDX_EQUITY)
    max_dd, open_, taken, skipped, blocked, cut = 0.0, [], [], 0, 0, 0
    why: Counter = Counter()
    curve, area, last_t = [], 0.0, ts[0]["entry_time"]

    def tick(x: int) -> None:  # open risk / balance is constant between events
        nonlocal area, last_t
        area += (x - last_t) * sum(p["risk"] for p in open_) / balance
        last_t = x

    def close_until(x: int, inclusive: bool) -> None:
        nonlocal balance, peak, max_dd
        for p in sorted((p for p in open_ if p["exit_time"] < x or (inclusive and p["exit_time"] == x)),
                        key=lambda p: p["exit_time"]):
            tick(p["exit_time"])
            open_.remove(p)
            balance += p["cost"] * p["pct"] / 100
            peak = max(peak, balance)
            max_dd = min(max_dd, 100 * (balance / peak - 1))
            curve.append((p["exit_time"], balance))

    for t in ts:
        close_until(t["entry_time"], inclusive=False)
        sym = t.get("real", t["symbol"])
        if block and any(p["sym"] == sym and p["exit_time"] > t["entry_time"] for p in open_):
            blocked += 1
            continue
        per_share = abs(t["entry"] - t["stop"])
        used = sum(p["cost"] for p in open_)
        risk_room = max_open * balance - sum(p["risk"] for p in open_)
        lim = [risk_frac * balance / per_share, risk_room / per_share, max_pos * balance / t["entry"],
               (min(bucket * balance, balance) - used) / t["entry"]]
        qty = min(min(lim[0], lim[1]), lim[2], lim[3])
        qty = np.floor(max(qty, 0) / 100) * 100
        arg = int(np.argmin(lim))
        if qty <= 0:
            skipped += 1
            why[REASONS[arg]] += 1
            continue
        cut += arg != 0
        tick(t["entry_time"])
        open_.append({"exit_time": t["exit_time"], "cost": qty * t["entry"], "risk": qty * per_share, "pct": t["pct"],
                      "sym": sym})
        taken.append((t, qty))
    end = max(p["exit_time"] for p in open_) if open_ else 0
    close_until(end, inclusive=True)
    span = max(last_t - ts[0]["entry_time"], 1)
    return {"return_pct": round(100 * (balance / eq0 - 1), 2), "max_drawdown_pct": round(max_dd, 1),
            "taken": len(taken), "skipped": skipped, "blocked": blocked, "cut": cut, "why": dict(why),
            "open_risk_pct": 100 * area / span, "positions": taken, "curve": curve}


def shuffles(ts: list[dict], run=None, n: int = N, seed: int = SEED) -> list[tuple[float, float]]:
    """(return, drawdown) over n reorderings of same-day entries, as round 7's orders(): one random permutation of
    symbol names a run. Ties (one stock, one day, two strategies) are broken by a second generator, so for one
    strategy the runs equal orders() exactly (`test`)."""
    run = run or acct
    rng, tie, syms, out = random.Random(seed), random.Random(seed + 1), sorted({t["symbol"] for t in ts}), []
    for _ in range(n):
        m = dict(zip(syms, rng.sample(syms, len(syms)), strict=True))
        xs = [{**t, "symbol": m[t["symbol"]], "real": t["symbol"]} for t in ts]
        tie.shuffle(xs)  # the sort is stable: only tied (entry_time, symbol) pairs keep this random order
        d = run(xs)
        out.append((d["return_pct"], abs(d["max_drawdown_pct"])))
    return out


def dist(runs: list[tuple[float, float]]) -> dict:
    r, n = sorted(x[0] for x in runs), len(runs)
    return {"p5": r[n // 20], "p25": r[n // 4], "med": st.median(r), "p75": r[3 * n // 4], "p95": r[-(n // 20)],
            "dd_med": st.median(x[1] for x in runs)}


def multi_days(ts: list[dict]) -> dict[int, list[dict]]:
    by: dict[int, list[dict]] = defaultdict(list)
    for t in ts:
        by[t["entry_time"]].append(t)
    return {d: g for d, g in by.items() if len(g) > 1}


def dump(name: str, obj) -> None:
    (OUT / name).write_text(json.dumps(obj, indent=1, default=str))


# ── commands ─────────────────────────────────────────────────
def test() -> None:
    """Self-checks: relabel and replica exactness, the random null equals round 7's orders(), keys are causal."""
    import idx_round7_confirm as c7
    data = keyed()
    for stem, ts in data.items():
        plain = acct(ts)
        assert acct(ordered(ts, lambda t: t["symbol"])) == plain, f"identity relabel changed {stem}"
        a = account(ts)
        assert (a["return_pct"], a["max_drawdown_pct"], a["taken"], a["skipped"]) == \
               (plain["return_pct"], plain["max_drawdown_pct"], plain["taken"], plain["skipped"]), stem
        assert account(ts, block=True)["return_pct"] == a["return_pct"], f"one-stock rule bites inside {stem}"
    rng = random.Random(1)
    for stem in PARENTS[:2]:
        ts = data[stem]
        for _ in range(20):  # replica == demo_account under random orders
            m = {s: rng.random() for s in {t["symbol"] for t in ts}}
            xs = ordered(ts, lambda t, m=m: m[t["symbol"]])
            a, d = account(xs), acct(xs)
            assert (a["return_pct"], a["max_drawdown_pct"], a["taken"]) == (d["return_pct"], d["max_drawdown_pct"], d["taken"])
    both = data[PARENTS[0]] + data[PARENTS[1]]
    a, d = account(both), acct(both)
    assert (a["return_pct"], a["taken"]) == (d["return_pct"], d["taken"]), "replica on a pooled set"
    # the null: equals round 7's orders() on v8 (seed 7)
    r7, d7 = c7.orders(data[PARENTS[0]])
    mine = shuffles(data[PARENTS[0]])
    assert sorted(x[0] for x in mine) == r7 and sorted(x[1] for x in mine) == d7, "null differs from round 7 orders()"
    # the relabel really controls the order: reversed alphabetical must change at least one parent
    changed = sum(acct(ordered(ts, lambda t: [-ord(ch) for ch in t["symbol"]]))["return_pct"] != acct(ts)["return_pct"]
                  for ts in data.values())
    assert changed > 0, "relabel does not move the account"
    # causality: keys recomputed on bars cut at the signal bar are the same
    picks = random.Random(3).sample([t for ts in data.values() for t in ts], 40)
    for t in picks:
        df = h6.bars(t["symbol"])
        i = int(df.index.as_unit("s").astype("int64").to_numpy().searchsorted(t["entry_time"]))
        k = key_table(df.iloc[:i])[-1]
        assert np.allclose(k, t["k"], rtol=1e-9, equal_nan=True), (t["symbol"], k, t["k"])
    slip = [t["entry"] / t["open"] - 1 for ts in data.values() for t in ts]
    nan = [sum(np.isnan(t["k"][j]) for ts in data.values() for t in ts) for j in range(5)]
    zero = Counter(year(t) for ts in data.values() for t in ts if t["k"][1] == 0 or np.isnan(t["k"][1]))
    print(f"test ok: relabel identity x7, replica == demo_account (7 plain, 40 random orders, 1 pooled), null == round 7 "
          f"orders(), reversed order moves {changed}/7 parents, keys causal on 40 trades")
    print(f"  entry / next open - 1: median {st.median(slip):+.4f}, min {min(slip):+.4f}, max {max(slip):+.4f}; "
          f"NaN keys K1..K5 {nan} of {sum(len(v) for v in data.values())}; K2 zero or NaN by year {dict(sorted(zero.items()))}")


def lever() -> None:
    """How much can order matter: multi-signal days, skips and why, the spread of 200 random reorderings."""
    data, rows = keyed(), []
    for stem, ts in data.items():
        md = multi_days(ts)
        a = account(ts)
        rr = dist(shuffles(ts))
        rows.append({"parent": SHORT[stem], "trades": len(ts), "days": len({t["entry_time"] for t in ts}),
                     "multi_day_pct": round(100 * len(md) / len({t["entry_time"] for t in ts}), 1),
                     "trades_on_multi_pct": round(100 * sum(map(len, md.values())) / len(ts), 1),
                     "taken": a["taken"], "taken_pct": round(100 * a["taken"] / len(ts), 1), "skip_why": a["why"],
                     "cut": a["cut"], "plain": a["return_pct"], **rr, "can_matter": a["taken"] / len(ts) <= 0.95})
    dump("lever.json", rows)
    for r in rows:
        print(f"{r['parent']:12} n {r['trades']:4} days {r['days']:3} multi {r['multi_day_pct']:4}% ({r['trades_on_multi_pct']}% of trades) "
              f"taken {r['taken']} ({r['taken_pct']}%) cut {r['cut']} why {r['skip_why']} | random p5 {r['p5']:+.0f} "
              f"p50 {r['med']:+.0f} p95 {r['p95']:+.0f} dd {r['dd_med']:.1f} | {'ok' if r['can_matter'] else 'DROP >95% taken'}")


def judge_one(ts: list[dict], rank, rrank, null: dict, ynull: dict) -> dict:
    f, rv = acct(ordered(ts, rank)), acct(ordered(ts, rrank))
    ys = {y: acct(ordered([t for t in ts if year(t) == y], rank))["return_pct"] for y in ynull}
    above = sum(ys[y] > ynull[y] for y in ynull)
    c = {"c1 >= p95": f["return_pct"] >= null["p95"], "c2 reverse <= median": rv["return_pct"] <= null["med"],
         "c3 dd": abs(f["max_drawdown_pct"]) <= 1.25 * null["dd_med"], "c4 years": above >= 6}
    return {"ret": f["return_pct"], "dd": abs(f["max_drawdown_pct"]), "rev": rv["return_pct"], "years_above": above,
            "years": ys, **c, "kept": all(c.values())}


def keys() -> None:
    """H-R1: 5 keys and their reverses on every parent where order can matter, judged against 200 reorderings; then
    200 placebo keys a parent (a random number per trade, judged the same way) measure what chance alone keeps."""
    data = keyed()
    lev = {r["parent"]: r for r in json.loads((OUT / "lever.json").read_text())}
    res, placebo = {}, {}
    for stem, ts in data.items():
        name = SHORT[stem]
        if not lev[name]["can_matter"]:
            continue
        null = dist(shuffles(ts))
        ynull = {y: dist(shuffles([t for t in ts if year(t) == y]))["med"] for y in YEARS
                 if any(year(t) == y for t in ts)}
        md = multi_days(ts)
        res[name] = {"null": null, "ynull": ynull}
        for j, (kname, _) in enumerate(KEYS):
            for rev in (False, True):
                tag = kname + (" rev" if rev else "")
                x = judge_one(ts, by_key(j, rev), by_key(j, not rev), null, ynull)
                first = [sorted(g, key=by_key(j, rev))[0]["r"] for g in md.values()]
                last = [sorted(g, key=by_key(j, rev))[-1]["r"] for g in md.values()]
                x["r_first"], x["r_last"] = round(st.fmean(first), 3), round(st.fmean(last), 3)
                res[name][tag] = x
        kept = 0
        for i in range(N):  # placebo: higher random number first, reverse = lower first
            u = {id(t): v for t, v in zip(ts, np.random.default_rng(1000 + i).random(len(ts)), strict=True)}
            kept += judge_one(ts, lambda t, u=u: (-u[id(t)],), lambda t, u=u: (u[id(t)],), null, ynull)["kept"]
        placebo[name] = kept
        print(f"{name:12} null p50 {null['med']:+.0f} p95 {null['p95']:+.0f} dd {null['dd_med']:.1f} | placebo kept {kept}/{N}")
        for tag, x in res[name].items():
            if tag in ("null", "ynull"):
                continue
            flags = "".join("x" if x[c] else "." for c in ("c1 >= p95", "c2 reverse <= median", "c3 dd", "c4 years"))
            print(f"   {tag:24} {x['ret']:+6.0f}% rev {x['rev']:+6.0f}% dd {x['dd']:4.1f} yrs {x['years_above']}/9 {flags} "
                  f"{'KEPT' if x['kept'] else ''} R first {x['r_first']:+.2f} last {x['r_last']:+.2f}")
    tally = {k + (" rev" if rv else ""): [p for p in res if res[p][k + (" rev" if rv else "")]["kept"]]
             for k, _ in KEYS for rv in (False, True)}
    dump("keys.json", {"results": res, "placebo_kept_of_200": placebo, "kept_on": tally,
                       "finalists": [k for k, v in tally.items() if len(v) >= 3]})
    print("kept on:", {k: v for k, v in tally.items() if v} or "none", "| finalists:", [k for k, v in tally.items() if len(v) >= 3] or "none")


def attack() -> None:
    """Checks on the H-R1 judging and on every key at or above the 95th percentile (kept or not): years counted with
    ties as 'not below' (in quiet years many reorderings give the same account, so the median is often hit exactly);
    unfillable positions (cost > 5% of the entry day's traded value) vs the random runs; the result with each year's
    trades removed and without the 5 stocks that earned the key run the most."""
    data, kj = keyed(), json.loads((OUT / "keys.json").read_text())["results"]
    stem_of = {SHORT[s]: s for s in PARENTS}
    loose = []
    for p, res in kj.items():
        for tag, x in res.items():
            if tag in ("null", "ynull"):
                continue
            ge = sum(x["years"][y] >= res["ynull"][y] for y in res["ynull"])
            need = 6 if len(res["ynull"]) == 9 else -(-2 * len(res["ynull"]) // 3)  # Foreign acc: 2/3 of its 5 years
            if x["c1 >= p95"] and x["c2 reverse <= median"] and x["c3 dd"] and ge >= need:
                loose.append(f"{p} {tag}")
    print("kept if ties count as above (and Foreign acc needs 4 of its 5 years):", loose or "none")
    out = {"loose_c4": loose}
    for p, res in kj.items():
        for tag, x in res.items():
            if tag in ("null", "ynull") or not x["c1 >= p95"]:
                continue
            ts, j, rev = data[stem_of[p]], [k for k, _ in KEYS].index(tag.removesuffix(" rev")), tag.endswith(" rev")
            fill = lambda a: sum(q * t["entry"] > 0.05 * t["val_entry"] for t, q in a["positions"]) / a["taken"]
            rng, syms, rand_fill = random.Random(SEED), sorted({t["symbol"] for t in ts}), []
            for _ in range(N):
                m = dict(zip(syms, rng.sample(syms, len(syms)), strict=True))
                rand_fill.append(fill(account([{**t, "symbol": m[t["symbol"]]} for t in ts])))
            a = account(ordered(ts, by_key(j, rev)))
            loyo = {}
            for y in res["ynull"]:
                rest = [t for t in ts if str(year(t)) != y]
                loyo[y] = acct(ordered(rest, by_key(j, rev)))["return_pct"] >= dist(shuffles(rest))["p95"]
            earn = Counter()
            for t, q in a["positions"]:
                earn[t["real"]] += q * t["entry"] * t["pct"] / 100
            top = {s for s, _ in earn.most_common(5)}
            rest = [t for t in ts if t["symbol"] not in top]
            no_top = acct(ordered(rest, by_key(j, rev)))["return_pct"], dist(shuffles(rest))
            out[f"{p} {tag}"] = {"unfillable_key": round(fill(a), 3), "unfillable_random_med": round(st.median(rand_fill), 3),
                                 "still_p95_without_year": loyo, "without_top5": [no_top[0], no_top[1]["med"], no_top[1]["p95"]],
                                 "top5": sorted(top)}
            print(f"{p} {tag}: unfillable {fill(a):.1%} vs random median {st.median(rand_fill):.1%} | still >= p95 without "
                  f"year: {sum(loyo.values())}/{len(loyo)} (fails without {[y for y, v in loyo.items() if not v]}) | without top 5 "
                  f"stocks {no_top[0]:+.0f}% vs random median {no_top[1]['med']:+.0f}, p95 {no_top[1]['p95']:+.0f}")
    dump("attack.json", out)


def monthly(curve: list[tuple[int, float]]) -> dict[str, float]:
    """Realized account return per calendar month (a month without an exit is 0)."""
    bal = {}
    for x, b in curve:
        bal[pd.Timestamp(x, unit="s").to_period("M")] = b
    s = pd.Series(bal).reindex(pd.period_range(min(bal), max(bal), freq="M")).ffill()
    r = s / s.shift(1).fillna(float(batch.IDX_EQUITY)) - 1
    return {str(k): float(v) for k, v in r.items()}


def sets() -> None:
    """H-R2: one account for several strategies, no second position in a held stock, vs the best member alone."""
    data = keyed()
    run_b = lambda xs: account(xs, block=True)
    calm = lambda ts: [t for t in ts if year(t) not in (2021, 2025)]
    single = {}
    for stem in PARENTS:
        ts = data[stem]
        single[stem] = {**dist(shuffles(ts, run_b)), "calm_med": dist(shuffles(calm(ts), run_b))["med"],
                        "open_risk": account(ts)["open_risk_pct"]}
    out = {}
    for name, members in SETS.items():
        ts = [{**t, "strat": SHORT[s]} for s in members for t in data[s]]
        runs = shuffles(ts, run_b)
        d = {**dist(runs), "calm_med": dist(shuffles(calm(ts), run_b))["med"]}
        plain = account(ts, block=True)
        best = max(members, key=lambda s: single[s]["med"])
        bs = single[best]
        crit = {"median >= best p75": d["med"] >= bs["p75"], "dd <= 1.25x": d["dd_med"] <= 1.25 * bs["dd_med"],
                "ahead without 2021, 2025": d["calm_med"] > bs["calm_med"]}
        # attacks: monthly correlation of members' own accounts; same open risk on the best member alone (shown only)
        mon = {s: monthly(account(data[s])["curve"]) for s in members}
        corr = []
        for i, a in enumerate(members):
            for b in members[i + 1:]:
                ms = sorted(set(mon[a]) & set(mon[b]))
                corr.append(round(float(np.corrcoef([mon[a][m] for m in ms], [mon[b][m] for m in ms])[0, 1]), 2))
        target, lo, hi = plain["open_risk_pct"], 1.0, 5.0
        for _ in range(20):  # bisection on risk per trade so the best member's time-weighted open risk matches the set's
            mid = (lo + hi) / 2
            rk = copy.deepcopy(RISK)
            rk["account"]["risk_per_trade_pct"] = mid
            lo, hi = (mid, hi) if account(data[best], risk=rk)["open_risk_pct"] < target else (lo, mid)
        rk = copy.deepcopy(RISK)
        rk["account"]["risk_per_trade_pct"] = round(lo, 2)
        hot = dist(shuffles(data[best], lambda xs, rk=rk: account(xs, risk=rk, block=True)))
        out[name] = {**d, "trades": len(ts), "blocked_plain": plain["blocked"], "taken_plain": plain["taken"],
                     "open_risk": round(target, 2), "best": SHORT[best], "best_dist": bs, **crit,
                     "kept": all(crit.values()), "monthly_corr": corr,
                     "best_at_same_open_risk": {"risk_per_trade_pct": round(lo, 2),
                                                "open_risk": round(account(data[best], risk=rk)["open_risk_pct"], 2),
                                                **hot}}
        o = out[name]
        print(f"{name:18} n {len(ts)} taken {plain['taken']} blocked {plain['blocked']} | median {d['med']:+.0f} "
              f"[p25 {d['p25']:+.0f}, p75 {d['p75']:+.0f}] dd {d['dd_med']:.1f} calm {d['calm_med']:+.0f} open risk {target:.2f}% "
              f"| best {SHORT[best]} med {bs['med']:+.0f} p75 {bs['p75']:+.0f} dd {bs['dd_med']:.1f} calm {bs['calm_med']:+.0f} "
              f"open risk {bs['open_risk']:.2f}% | {'KEPT' if o['kept'] else 'not kept ' + str([k for k, v in crit.items() if not v])}")
        print(f"   corr {corr} | {SHORT[best]} at {lo:.2f}% risk a trade (open risk {o['best_at_same_open_risk']['open_risk']}%): "
              f"median {hot['med']:+.0f} dd {hot['dd_med']:.1f}")
    dump("sets.json", {"singles": {SHORT[s]: v for s, v in single.items()}, "sets": out})


if __name__ == "__main__":
    {"test": test, "lever": lever, "keys": keys, "attack": attack, "sets": sets}[sys.argv[1]]()
