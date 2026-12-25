"""Build config/round23/idx_neural_six.json (what each slot book holds), and check the live module on the reviewer's table.

    python wire_idx_neural_six.py seed              the 45 books from 2010 on: test fixture, targets against the reviewer's,
                                                    and the paper account (stock_book) with my orders against his returns
    python wire_idx_neural_six.py start <session> <scratch folder>
                                                    the config: 60 sessions of the live ranking, played from cash to that session.
                                                    Not the table's holdings: its ranking is another one (mean of five net sets), and the
                                                    account would buy names that the live ranking sells again within ten sessions
    python wire_idx_neural_six.py live <session> <scratch folder>
                                                    the live data path: ranking against the table's, then a dry run on a blank ledger

Next January: rebuild the table and the nets (round22/idx_dead, review_idx_books_2), then review_costs_stocks/prep.py and n2.py (does he
still pick the six versions and 4%?), then `seed` and `start`. Nothing here writes in data/portfolio."""
from __future__ import annotations

import copy
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT, REV = HERE.parents[2], HERE / "review_costs_stocks"
sys.path[:0] = [str(ROOT / "src"), str(REV)]
OUT, FIXTURE = ROOT / "config/round23/idx_neural_six.json", ROOT / "tests/fixtures/round23/idx_neural_six.npz"
if not OUT.exists():  # the module reads it on import
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text('{"day": "", "books": {}}', encoding="utf-8")
from lemma.forwardtest import idx_neural as nn
from lemma.forwardtest import idx_neural_six as six
from lemma.forwardtest import idx_panel
from lemma.forwardtest import idx_vote as iv
from lemma.forwardtest import stock_book as sb

t0 = time.time()
KEYS = ("O", "C", "F", "adj", "tk", "v20", "nobuy", "nosell")


def say(*a: object) -> None:
    print(f"{time.time() - t0:5.0f}s", *a, flush=True)


def table() -> tuple[dict, list[list[int]]]:
    """The reviewer's arrays from 2010 on under the live names, and the ranking of every close (column numbers, best first)."""
    with np.load(REV / "data/px.npz") as z:
        days = pd.DatetimeIndex(z["days"]).as_unit("ns")
        w0 = int(np.argmax(days.year >= 2010))
        X = {k: z[k][w0:] for k in KEYS}
        pool, names = z["pool"][w0:], [f"{n}.JK" for n in z["names"]]
    s = np.load(REV / "data/score_refit.npy", mmap_mode="r")[w0:]
    s = np.where(pool & np.isfinite(s), s, -np.inf)
    order = np.argsort(-s, axis=1, kind="stable")[:, :60]
    best = [[int(j) for j in row if s[t, j] > -np.inf] for t, row in enumerate(order)]
    traded = {k: X[k].astype("float64") for k in ("O", "C", "F", "adj", "v20")}
    # L only serves stops, and these books have none
    D = {**traded, "value": traded["v20"], "L": traded["C"], "gate": [np.ones(len(s), bool)], "names": names, "days": days[w0:],
         "tk": X["tk"].astype("float64"), "nobuy": X["nobuy"].astype(bool), "nosell": X["nosell"].astype(bool), "w0": w0}
    return six.flat(D), best


def today(D: dict, t: int) -> dict[str, np.ndarray]:
    return {"tick": D["tk"][t], "nobuy": D["nobuy"][t], "nosell": D["nosell"][t]}


def account(D: dict, W: np.ndarray, a: int) -> np.ndarray:
    """stock_book itself on the table's prices with the live orders. A dividend arrives as more shares, as in the table."""
    T, names, col = len(W), D["names"], {n: j for j, n in enumerate(D["names"])}
    scale, cfg, now = pd.DataFrame(np.where(np.isfinite(D["C"]), D["adj"], np.nan)).ffill().to_numpy(), sb._idx_cfg(), {}
    sb._idx_cfg, sb.impossible = lambda: cfg, lambda *x: False
    sb._locked = lambda b, bar, side, day: bool(D["nobuy" if side == "buy" else "nosell"][now["t"], int(bar["j"])])
    L = copy.deepcopy(sb.BLANK) | {"cash": 1e8, "equity": 1e8, "peak": 1e8}
    out, sent = np.zeros(T), 0
    for t in range(a, T):
        now["t"] = t
        want = {names[j]: min(float(W[t - 1, j]), six.MOST) for j in np.flatnonzero(W[t - 1])}
        new = six.orders(want, {n: D["value"][t - 1, col[n]] for n in want}, L)
        waiting = [o for o in L["orders"] if o.get("waits") and o["sym"] not in {n["sym"] for n in new}]
        L["orders"], bars, sent = waiting + new, {}, sent + len(new)
        for n in set(L["positions"]) | {o["sym"] for o in L["orders"]}:
            j = col[n]
            if np.isfinite(D["C"][t, j]):
                g = D["adj"][t, j]
                split = g / scale[t - 1, j]
                bars[n] = pd.Series({"open": D["O"][t, j] / g, "high": np.inf, "low": np.inf, "close": D["C"][t, j] / g, "volume": 1.0,
                                     "prev": np.nan, "split": split if abs(split - 1) > 2e-5 else 0.0, "div": 0.0, "j": j})
        before = L["equity"]
        sb.play(six.BOOK, L, bars, str(D["days"][t].date()))
        L["killed"], out[t] = None, L["equity"] / before - 1
        L["days"], L["trades"] = L["days"][-1:], L["trades"][-1:]
    say("orders sent", sent, "a year", round(sent / ((T - a) / 243)), "| account grew to Rp bn", round(L["equity"] / 1e9, 1))
    return out


def seed() -> None:
    import acct  # the reviewer's engine

    D, best = table()
    T, w0, names = len(D["C"]), D.pop("w0"), D["names"]
    zero = T - 1  # start days count from the seed day
    books = {k: {"cash": 1.0, "held": {}} for k in six.WEIGHT}
    W, lo, hi = np.zeros((T, len(names))), *D["days"].searchsorted(pd.to_datetime(["2026-01-12", "2026-02-14"]))
    col, start = {n: j for j, n in enumerate(names)}, None
    for t in range(T):
        if t:
            six.advance(books, D, t, t - zero, today(D, t), best[t - 1:t] * 2)
        for n, x in six.target(books, D, t, t - zero, [best[t]] * 2).items():
            W[t, col[n]] = x
        if t == lo:
            start = json.loads(json.dumps(iv.pack(books, D, t), default=float))
    say("45 books played, last session", D["days"][-1].date())
    P6 = np.load(REV / "data/N6_refit_1.npy", mmap_mode="r")[w0:]
    a = int(np.argmax(D["days"].year >= 2011))
    gap = np.abs(np.minimum(P6[a:], six.MOST) - W[a:])
    say("targets against the reviewer's, 2011 on: sum of gaps a day, median", np.median(gap.sum(1)).round(4), "95%",
        np.quantile(gap.sum(1), 0.95).round(4), "largest single gap", gap.max().round(4), "correlation",
        np.corrcoef(P6[a:].ravel(), W[a:].ravel())[0, 1].round(5))
    say("last target", {names[j]: round(W[-1, j], 3) for j in np.argsort(-W[-1])[:9] if W[-1, j] > 0})
    use = np.unique(np.concatenate([np.flatnonzero((W[lo:hi] > 0).any(0)), *(np.array(b[:20]) for b in best[lo:hi]),
                                    [col[n] for b in start.values() for n in b["held"]]]).astype(int))
    back = {j: i for i, j in enumerate(use)}
    FIXTURE.parent.mkdir(exist_ok=True)
    np.savez_compressed(FIXTURE, **{k: D[k][lo:hi][:, use].astype("float32") for k in ("O", "C", "F", "adj", "value", "tk")},
                        **{k: D[k][lo:hi][:, use] for k in ("nobuy", "nosell")}, names=np.array([names[j] for j in use]), since=lo - zero,
                        order=np.array([[back[j] for j in b[:20]] for b in best[lo:hi]], "int16"), want=P6[lo:hi][:, use],
                        start=json.dumps(start))
    say("fixture", FIXTURE.stat().st_size // 1000, "KB")
    full = np.zeros((acct.T, acct.N))
    full[w0:] = W
    off = 0 * acct.rf
    run = lambda w, **k: acct.acct(w, six.BAND, 1, rate=off, cmax=1 / 3 + 1e-9, **k)["ret"]
    his = np.load(REV / "data/N6_refit_1.npy", mmap_mode="r")
    mine = np.zeros(acct.T)
    mine[w0:] = account(D, W, a)
    chain = pd.read_csv(REV / "returns_rebuilt_neural_averaged.csv")["ret"].to_numpy()
    i = acct.i0
    rows = {"his targets, his account": run(his), "his targets, decided at the close, no turning back": run(his, pre=2),
            "live books, his account": run(full), "live books, decided at the close": run(full, pre=2),
            "live books, live orders, stock_book": mine}
    for n, r in rows.items():
        s = acct.stat(r)
        print(f"{n:52}", s["cagr"], s["sharpe"], s["dd"], "ex best year", s["ex1"], "| day against the reviewed returns",
              np.corrcoef(r[i], chain)[0, 1].round(4), flush=True)
    print(acct.stat(mine)["years"])


def panel(session: pd.Timestamp) -> tuple[dict, dict]:
    scratch = Path(sys.argv[3])  # the live books' price file and state are read and written by the app alone
    if not (scratch / "bars.parquet").exists():
        shutil.copy(idx_panel.CACHE / "bars.parquet", scratch / "bars.parquet")
    idx_panel.CACHE, six.STATE = scratch, scratch / "state.json"
    six.STATE.unlink(missing_ok=True)
    p = idx_panel.load(session)
    m = iv.frames(p, nn.exchange(p))
    D = six.flat(iv.signals(m))
    say("live panel", D["days"][-1].date())
    return m, D


def start(session: pd.Timestamp) -> None:
    m, D = panel(session)
    end, cfg, books = len(D["days"]) - 1, sb._idx_cfg(), {k: {"cash": 1.0, "held": {}} for k in six.WEIGHT}
    best = iv.ranked(m, D["days"][end - 60])
    for t in range(end - 59, end + 1):
        six.advance(books, D, t, t - end, iv.locks(m, t, cfg), best)
        best = iv.ranked(m, D["days"][t])
    tidy = {k: {"cash": round(float(b["cash"]), 8),
                "held": {n: [round(float(h[0]), 8), 0.0, bool(h[2]), int(h[3])] for n, h in b["held"].items()}}
            for k, b in iv.pack(books, D, end).items()}
    first = [D["names"][j] for j in best[1][:20]]
    OUT.write_text(json.dumps({"day": str(session.date()), "best": first, "books": tidy}, indent=0), encoding="utf-8")
    say("first target", {n: round(x, 3) for n, x in sorted(six.target(books, D, end, 0, best).items(), key=lambda v: -v[1])})


def live(session: pd.Timestamp) -> None:
    D0, best = table()
    m, D = panel(session)
    for day in D0["days"][-6:]:
        was, got = [D0["names"][j] for j in best[D0["days"].get_loc(day)]], [D["names"][j] for j in iv.ranked(m, day)[1]]
        print(day.date(), "of the best 5, 12, 20 of the table the live ranking has", *(len(set(was[:n]) & set(got[:n])) for n in (5, 12, 20)))
    blank = copy.deepcopy(sb.BLANK) | {"cash": 1e8, "equity": 1e8, "peak": 1e8}
    for turn in ("from the seed", "from the kept state"):
        c0 = time.time()
        got = six.decide(session, blank)
        say(turn, round(time.time() - c0, 1), "s")
        for o in got:
            print("  ", o)


if sys.argv[1] == "seed":
    seed()
elif sys.argv[1] == "start":
    start(pd.Timestamp(sys.argv[2]))
else:
    live(pd.Timestamp(sys.argv[2]))
