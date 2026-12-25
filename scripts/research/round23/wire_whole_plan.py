"""The Whole Plan (src/lemma/forwardtest/whole_plan.py): its code against the reviewed account, and its pass and drop row. Prints only, writes nothing.

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round23/wire_whole_plan.py parity
    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round23/wire_whole_plan.py falls      how often a sound account falls that far
    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round23/wire_whole_plan.py row"""

import inspect
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
FALL, HIT, PLAN, BILL = 30, 1.4, 0.217, 0.036  # the line proposed; how often it ends a sound account within a year (falls); the reviewed middle growth a year; the plan's bill rate


def reviewed():
    """The reviewer's module and the corrected pieces as they went into his aggressive account."""
    sys.path.insert(0, str(HERE / "review_portfolio"))
    import corr as c

    R = c.fix(c.panel())
    D = c.add_day(R, c.CNEW, "aggressive")[0]
    return c, D.assign(bills=c.BILL.reindex(D.index, method="ffill"))


def parity():
    """The pieces' reviewed returns written as ledgers and added up by the live code."""
    from lemma.forwardtest import flow_book as fb
    from lemma.forwardtest import whole_plan as wp

    c, D = reviewed()
    old, Z = pd.read_parquet(HERE / "review_portfolio/corrected.parquet")["aggressive"], D.loc["2022":"2026-11-30"].fillna(0.0)
    want = next(iter(wp.shares().values()))
    wp.shares = lambda: {"2022-01-01": want}
    equity, rows = fb.EQUITY0, []
    for d, x in Z.iterrows():
        made, paid = equity * (0.56 * x.f_c + 0.44 * x.l_c), equity / 2 * x.bills if rows else 0.0
        equity += made + paid
        rows.append({"day": str(d.date()), "price": made, "funding": 0.0, "cost": 0.0, "interest": paid, "equity": equity, "on_exchanges": equity / 2})
    last = {"checked": "2026-12-31", "killed": None, "positions": {}}
    L = {wp.coin_desk.RULE: last | {"days": rows}} | {
        r: last | {"days": [{"day": str(d.date()), "ret_pct": 100 * x} for d, x in Z[k].items()]}
        for r, k in zip(list(wp.PIECES)[1:], ("v_c", "t_c", "engA_x", "desk_x", "dayh"), strict=True)}
    days, _ = wp.add_up(L, date(2026, 12, 25))
    live = pd.Series([d["ret_pct"] / 100 for d in days], Z.index)
    direct = want[wp.coin_desk.RULE] * (0.56 * Z.f_c + 0.44 * Z.l_c) + want["bills"] * Z.bills + sum(
        want[r] * Z[k] for r, k in zip(list(wp.PIECES)[1:], ("v_c", "t_c", "engA_x", "desk_x", "dayh"), strict=True))
    print("live code against the plain sum, largest difference of a day:", float((live - direct).iloc[1:].abs().max()))
    each = pd.concat([(g[w.index] * w).sum(axis=1) for y, g in Z.groupby(Z.index.year)
                      for w in [c.wts(c.CNEW, 1.0, 0.6)(D, y, c.CNEW, *c.ACC["aggressive"])[0]]])
    for name, r in {"reviewed": old, "his shares of each January, the same every day": each, "live code, shares of 2027 every day": live}.items():
        print(f"{name:48}", {k: str(v) for k, v in c.stats(r).items()}, "like the reviewed one", round(r.corr(old), 3), "since 2025", round(100 * ((1 + r["2025":]).prod() ** (365 / len(r["2025":])) - 1), 1))


def falls():
    """The reviewer's random paths, asked how often the account falls by 25, 30 or 38% from its top."""
    c, D = reviewed()
    code = inspect.getsource(c.forward).replace("half=100 * float((dd >= 50).mean())", "half=[100 * float((dd >= z).mean()) for z in (20, 25, 30, 38)]")
    assert "(20, 25, 30, 38)" in code
    exec(code, c.__dict__)  # noqa: S102 - the reviewer's own function with one output more
    T, (w, m) = c.plan(D, c.CNEW, True), c.wts(c.CNEW, 1.0, 0.6)(D, 2027, c.CNEW, *c.ACC["aggressive"])
    for name, days, edge in (("one year", 365, "plan"), ("three years", 1095, "plan"), ("three years, half the edge", 1095, "half")):
        P = [c.forward(D, w, m, T, 1.0, 2.0, 0.6, read="net", edge=edge, seed=s, N=5000, days=days) for s in (1, 2, 3)]
        print(name, "| planned", round(np.mean([p["yr"] for p in P]), 1), "bad case", round(np.mean([p["bad"] for p in P]), 1), "| falls of 20, 25, 30, 38%:", np.mean([p["half"] for p in P], axis=0).round(1))


def row():
    """The method of paper_gap_2/pass_drop_round23.py. The interest that comes with or without an edge: bills on the 13.8% off the exchanges and on the
    US money, which its two accounts keep in bills when they hold nothing."""
    sys.path.insert(0, str(HERE / "paper_gap_2"))
    import accounts as ac
    import pass_drop as p
    import pass_drop_round23 as q

    k, r = "whole-plan", pd.read_parquet(HERE / "review_portfolio/corrected.parquet")["aggressive"]
    r.index = pd.DatetimeIndex(r.index).as_unit("ns")
    interest = (0.1383 + 0.3723) * BILL
    mean = np.log1p(PLAN) + (r.std() * 365.25**0.5) ** 2 / 2  # daily returns are added up here, so the growth a year becomes their yearly sum
    p.books = pd.DataFrame({"a": [mean - interest], "mean": [r.mean() * 365.25], "c": [np.nan]}, index=[k])
    p.T, ac.A, ac.load = {k: {"venue": "mixed", "tier": "MOONSHOT", "halt": FALL}}, {k: ("whole_plan", None, k)}, lambda: {k: r}
    B = p.prepare()
    print({a: round(float(b), 3) for a, b in B[k].items() if a != "x"}, "sum of a planned year", round(float(mean), 3), "interest", round(interest, 4))
    import groups_of

    groups_of.of = lambda _: "All stock and coin accounts"
    out = q.table(B, p.block_days(np.random.default_rng(23)), {k: "whole_plan"}, p.T, {k: FALL}, {k: HIT}, {}, {k: interest})
    print(out.T.to_string())
    print(out.to_csv(index=False, header=False))


if __name__ == "__main__":
    {"parity": parity, "falls": falls, "row": row}[sys.argv[1]]()
