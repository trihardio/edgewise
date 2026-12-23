"""What src/lemma/forwardtest/big_money_lean.py needs from the review of Big Money Lean.

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round20/wire_big_money_lean.py pick
    ... wire_big_money_lean.py seed      the reviewer's values and members, August to 29 November 2026 -> data/cache/big_money_lean/ (this Mac only),
                                         the days after that from the venues: his panel lacks a third of 30 November and three December members
    ... wire_big_money_lean.py fixture   his values and his own weights on eight days, and real answers of both venues -> tests/fixtures/round20/
    ... wire_big_money_lean.py check     the live readers in a scratch folder against his values and weights of 21 December 2026

`pick` is the lab's procedure as the reviewer rebuilt it (`r2_lean.chain`): every 1 January and 1 July the 20 of 486 versions with the best
Sharpe on all fills up to two days before. Run on 24 December 2026 with fills to 22 December, so the choice for 1 January 2027 misses its
last eight days. For a later choice, bring the reviewer's panel up to date (r1_panel.py), rerun r2_lean.py, then this.
"""
import itertools
import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT, REV = HERE.parents[2], HERE / "review_insider_crypto"
sys.path[:0] = [str(ROOT / "src"), str(REV)]
CONFIG, FIX = ROOT / "config/round20/big_money_lean.json", ROOT / "tests/fixtures/round20/big_money_lean.npz"
FACTS = [(f, n) for n in (1, 3, 7) for f in ("lean", "size", "both")]
KEYS = ("ttp", "tta", "ls")


def pick() -> None:
    import r2_lean as r2
    s0, ix = int(np.searchsorted(r2.days, pd.Timestamp("2023-11-01"))), r2.days + pd.Timedelta(days=1)
    names = [(side, *v[0], *v[1:]) for v in itertools.product(FACTS, (.1, .2, .3), (0, .1, .2), (1, 3, 7)) for side in (1, -1)]
    R = pd.DataFrame(np.load(REV / "data/my_versions.npz")["R"].astype(float), ix[s0:-1], pd.MultiIndex.from_tuples(names))
    print("the reviewer's chain again:", r2.stat(r2.chain(R)[0]))
    picks = {}
    for a in ("2026-07-01", "2027-01-01"):
        p = R[R.index < pd.Timestamp(a) - pd.Timedelta(days=1)]
        picks[a] = [list(k) for k in (p.mean() / p.std()).nlargest(20).index]
        print(a, len(p), "days to", p.index[-1].date(), "| shared with the half year before", len({tuple(k) for k in picks[a]} & {tuple(k) for k in picks["2026-07-01"]}))
    about = ("Big Money Lean, round 20. picks: from that day on these 20 versions are averaged: the best Sharpe among the reviewer's 486 on all fills before it. "
             "A version: [side, fact, days averaged, share a side, wider band to stay in, days held]. 2027-01-01 is chosen on fills to 22 December 2026. "
             "Made by scripts/research/round20/wire_big_money_lean.py pick.")
    rows = ",\n  ".join(f'"{a}": [\n    ' + ",\n    ".join(json.dumps(v) for v in p) + "]" for a, p in picks.items())
    CONFIG.write_text(f'{{"about": {json.dumps(about)},\n "picks": {{\n  {rows}}}}}\n', encoding="utf-8")


def panel(first: str):
    """The reviewer's panel from `first` on, with the coins that were members in it."""
    Z = np.load(REV / "data/panel.npz", allow_pickle=True)
    days = pd.DatetimeIndex(Z["days"], tz="UTC")
    t = int(days.searchsorted(pd.Timestamp(first, tz="UTC")))
    M = Z["M"][t:]
    j = np.flatnonzero(M.any(0))
    return days[t:], [str(c) for c in Z["coins"][j]], M[:, j], {v: {k: Z[f"{v[0].upper()}_{k}"][t:, j] for k in KEYS} for v in ("binance", "gate")}


def seed() -> None:
    from lemma.forwardtest import big_money_lean as bm
    days, coins, M, X = panel("2026-08-01")
    parts = []
    for v, x in X.items():
        t, j = np.nonzero(np.isfinite(np.stack(list(x.values()))).all(0) & (days < pd.Timestamp("2026-11-30", tz="UTC"))[:, None])
        parts.append(pd.DataFrame({"venue": v, "sym": np.array(coins)[j], "day": days[t]} | {k: x[k][t, j].astype(float) for k in KEYS}))
    d = pd.concat(parts, ignore_index=True)
    if (bm.CACHE / "ratios.parquet").exists():
        raise SystemExit("the cache is already there")
    bm._keep(d, "ratios.parquet")
    bm._keep(json.dumps({f"{a:%Y-%m}": sorted(np.array(coins)[M[days.get_loc(a)]].tolist()) for a in days if a.day == 1 and a.month < 12}), "members.json")
    w = bm.target(pd.Timestamp.now(tz="UTC").floor("D") - bm.DAY)
    print(len(d), "rows to", d["day"].max().date(), "from the review |", len(w), "coins in today's target, gross", round(float(w.abs().sum()), 3), "|", bm.CACHE)


def his_weights(versions, r2, last: int = 75):
    """The reviewer's own functions on his own panel from November 2023 on; the last rows of the average of these versions."""
    s0, can = int(np.searchsorted(r2.days, pd.Timestamp("2023-11-01"))), r2.returns()[2]
    b, g = r2.facts("B", r2.M), r2.facts("G", r2.M)
    return sum(s * r2.book(r2.rk(b[f, n] + g[f, n]), can, c, w, h, s0) for s, f, n, c, w, h in versions)[-last:] / len(versions), can[-last:]


def fixture() -> None:
    import r2_lean as r2

    from lemma.forwardtest import big_money_lean as bm
    days, coins, M, X = panel("2026-10-10")
    at = [r2.C.index(c) for c in coins]
    W = {a: his_weights(v, r2, len(days)) for a, v in bm.PICKS.items()}
    ret, fund, _ = r2.returns()
    show = list(range(len(days) - 14, len(days), 2)) + [len(days) - 1]
    raw = {}  # what the venues really answered, to be read by `binance` and `gate` in the test
    for c in ("ZECUSDT", "1000PEPEUSDT", "EVAAUSDT"):
        name, hour = bm.on_gate(c), int(pd.Timestamp("2026-12-21 23:00", tz="UTC").timestamp())
        slim = lambda rows: [{k: r[k] for k in ("time", *bm.GATE_KEYS)} for r in rows]
        raw[c] = {**{p: bm.read(f"{bm.Binance.base}/futures/data/{p}", symbol=c, period="1d", limit=6) for p in bm.PATHS},
                  "1d": slim(bm.ask("contract_stats", contract=name, interval="1d", limit=6)), "1h": slim(bm.ask("contract_stats", contract=name, interval="1h", limit=1, **{"from": hour}))}
    np.savez_compressed(FIX, first=str(days[0].date()), n=len(days), coins=np.array(coins), member=np.packbits(M), can=np.packbits(next(iter(W.values()))[1][:, at]),
                        **{f"{v}_{k}": X[v][k].astype("float32") for v in X for k in KEYS}, show=np.array(show),
                        **{f"want_{a}": w[show][:, at].astype("float32") for a, (w, _) in W.items()},
                        ret=(ret - fund)[-len(days):][:, at].astype("float32"), raw=json.dumps(raw))
    print(FIX.stat().st_size, "bytes;", len(coins), "coins;", {a: np.abs(w[show]).sum(1).round(3).tolist() for a, (w, _) in W.items()})


def check() -> None:
    """A cold start on another computer, for the evening of 21 December 2026, from the venues' own answers of today."""
    import r2_lean as r2

    from lemma.forwardtest import big_money_lean as bm
    bm.CACHE, bm.SECONDS = Path(os.environ.get("LEAN_OUT", tempfile.mkdtemp())), 900.0
    day = pd.Timestamp("2026-12-21", tz="UTC")
    w = bm.target(day)
    days, coins, M, X = panel("2026-11-22")
    live, his = set(bm.members(day.replace(day=1))), set(np.array(coins)[M[-1]])
    print("members of December: shared", len(live & his), "| only live", sorted(live - his), "| only his", sorted(his - live))
    d = pd.read_parquet(bm.CACHE / "ratios.parquet")
    for v in X:
        a = d[d["venue"] == v]
        for k in KEYS:
            his = pd.DataFrame(X[v][k], days, coins).stack().rename_axis(["day", "sym"])
            both = a.set_index(["day", "sym"])[k].to_frame("live").join(his.rename("his"), how="inner").dropna()
            gap = {s: (both["live"] / both["his"].groupby(level=1).shift(s) - 1).abs().median() for s in (-1, 0, 1)}
            print(v, k, len(both), f"values; median gap to his day before {gap[1]:.5f}, same day {gap[0]:.5f}, day after {gap[-1]:.5f}",
                  "| off by over 1%:", int(((both["live"] / both["his"] - 1).abs() > .01).sum()))
    his = pd.Series(his_weights(bm.pick(day), r2)[0][-2], r2.C)
    x, y = w.align(his[his != 0], fill_value=0.0)
    print(f"weights of 21 December: correlation {np.corrcoef(x, y)[0, 1]:.4f}, sum of gaps {(x - y).abs().sum():.4f} of a gross of {y.abs().sum():.3f}")
    print("largest gaps", (x - y).abs().nlargest(6).round(4).to_dict())


if __name__ == "__main__":
    {"pick": pick, "seed": seed, "fixture": fixture, "check": check}[sys.argv[1]]()
