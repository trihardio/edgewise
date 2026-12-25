"""Recovery Leaders, average of 128: the live module on the reviewer's price table, against his wishes and his returns.
`python wire_idx_recovery.py his OUT.csv` writes his account without interest; `python wire_idx_recovery.py mine OUT.csv [FIXTURE.npz]` then checks
1. the wishes at every close since 2010, played once from the start, against his; 2. the same from 800 sessions, as the app plays them;
3. the app's paper account on those wishes against his account. Run both through scripts/heavy.py, one after the other."""

import copy
import pathlib
import sys

import numpy as np
import pandas as pd

RR = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RR / "round23/review_idx_weak"))


def his(out: str) -> None:
    import recov

    w = np.load(RR / "round23/review_idx_weak/data/rec_w.npy").astype(float)
    r = pd.DataFrame({"open": recov.account(w, avg=False, bills=False), "average": recov.account(w, bills=False)})["2013":"2026-12-21"]
    r.to_csv(out, index_label="date")
    show(r)


def show(r: pd.DataFrame) -> None:
    for k, x in r.items():
        e = (1 + x).cumprod()
        print(f"{k:8s} {100 * (e.iloc[-1] ** (242 / len(x)) - 1):5.1f}% a year, Sharpe {x.mean() / x.std() * 242 ** .5:.2f},",
              f"fall {-100 * (e / np.maximum(e.cummax(), 1) - 1).min():.1f} |",
              {int(y): round(100 * v, 1) for y, v in ((1 + x).groupby(x.index.year).prod() - 1).items()})


def fixture(ir, m, label, X, theirs: np.ndarray, out: str) -> None:
    """What the versions read around one recovery, for tests/test_idx_recovery.py: 90 closes before it, then from no wishes to the 160th close."""
    days = m["C"].index
    a = max(t for t in range(400, days.searchsorted(pd.Timestamp("2024-01-01"))) if not theirs[t].any() and theirs[t + 1].any()
            and theirs[t + 1:t + 160].sum(1).max() > 0.5)
    ir.regime.label = lambda x: label(X).reindex(x.index)
    D = ir.signals(m)
    ir.regime.label = label
    rows, cols = slice(a - 90, a + 160), np.flatnonzero(theirs[a:a + 160].any(0))
    cut = lambda f: np.asarray(f)[rows][:, cols]
    np.savez_compressed(out, day=str(days[a].date()), theirs=cut(theirs), **{k: cut(D[k]).astype("float32") for k in ("C", "rank", "stop", "trail")},
                        **{f"high{h}": cut(f) for h, f in D["new_high"].items()}, **{f"average{k}": cut(f).astype("float32") for k, f in D["average"].items()},
                        **{f"{w}_{k}": np.asarray(D[w][k])[rows] for w in ("weak", "fine") for k in ("ihsg", "breadth")})
    print("fixture from", days[a].date(), len(cols), "stocks")


def mine(out: str) -> None:
    from lemma.forwardtest import idx_recovery as ir
    from lemma.forwardtest import stock_book as sb

    z = np.load(RR / "round22/idx_dead/data/mirror/new/scripts/research/round20/review_idx_improve/data/panel.npz")
    every = pd.DatetimeIndex(z["days"]).as_unit("ns")
    a = every.searchsorted(pd.Timestamp("2010-01-01"))
    days, names = every[a:], [str(x) + ".JK" for x in z["names"]]
    m = {k: pd.DataFrame(z[k][a:].astype(float), days, names) for k in ("O", "H", "L", "C", "R", "val")}
    on = (m["val"] > 0) & m["C"].notna()
    m = {k: f.where(on) for k, f in m.items()}
    m["V"] = m["val"] / m["R"]
    X = pd.Series(z["X"], every)
    m["X"] = X[days]
    label = ir.regime.label
    ir.regime.label = lambda x: label(X).reindex(x.index)  # the averages of the first days need the years before
    want = ir.target(ir.signals(m))
    ir.regime.label = label
    theirs, since = np.load(RR / "round23/review_idx_weak/data/rec_w.npy"), days >= "2013"
    gap = np.abs(want - theirs)[since]
    print(f"1. {since.sum()} closes: largest gap in one name {gap.max():.1e}, invested {want[since].sum(1).mean():.3f} / {theirs[since].sum(1).mean():.3f}")
    worst, picked = 0.0, range(1000, len(days), 45)
    for t in picked:
        part = ir.target(ir.signals({k: f.iloc[t - 799:t + 1] for k, f in m.items()}))[-1]
        worst = max(worst, np.abs(part - want[t]).max())
    print(f"2. from 800 sessions on {len(picked)} days: largest gap in one name {worst:.1e}")

    if len(sys.argv) > 3:
        fixture(ir, m, label, X, theirs, sys.argv[3])

    cfg = sb._idx_cfg()
    sb._idx_cfg, sb.impossible = lambda: cfg, lambda *_: False  # the config holds today's price limits, older years had others
    q = m["R"].ffill() / m["C"].ffill()
    step = (q.shift(1) / q).fillna(1)  # a dividend or split shows as a step in the total-return price: played as a split
    bars = {"open": m["O"].where(m["O"] > 0, m["C"]) * q, "high": m["H"] * q, "low": m["L"] * q, "close": m["R"],
            "volume": m["V"], "prev": m["R"].ffill().shift(1) / step, "split": step.where((step - 1).abs() > 2e-5, 0.0)}
    bars |= ir.guard(bars)
    cols, block = list(bars), np.stack([f.to_numpy() for f in bars.values()], axis=2)
    at = {n: j for j, n in enumerate(names)}
    L = copy.deepcopy(sb.BLANK) | {"cash": 1e8, "equity": 1e8, "peak": 1e8}
    for t in range(days.searchsorted(pd.Timestamp("2012-10-01")) - 1, len(days)):
        need = set(L["positions"]) | {o["sym"] for o in L["orders"]}
        if L["last"] or need:
            sb.play(ir.BOOK, L, {s: pd.Series(block[t, at[s]], cols) for s in need if on[s].iloc[t]}, str(days[t].date()))
        waiting = [o for o in L["orders"] if o.get("waits")]
        new = ir.orders({names[j]: want[t, j] for j in np.flatnonzero(want[t])}, L)
        L["orders"] = [o for o in waiting if o["sym"] not in {n["sym"] for n in new}] + new
    ret = pd.Series({pd.Timestamp(d["day"]): d["ret_pct"] / 100 for d in L["days"]}).reindex(days).fillna(0)["2013":"2026-12-21"]
    r = pd.read_csv(out, index_col=0, parse_dates=True).assign(app=ret)
    show(r)
    print(f"3. daily correlation of the app with his account at the open {r['app'].corr(r['open']):.4f}, mean gap a day",
          f"{(r['app'] - r['open']).abs().mean():.5%}, trades {len(L['trades'])}, stop rule {L['killed']}")
    r.to_csv(out)


{"his": his, "mine": mine}[sys.argv[1]](sys.argv[2])
