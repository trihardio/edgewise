"""Filing Drift at the first auction, for paper: the January pick of the hedge, and what the form that trades live made in the reviewer's simulator.

Run from the project folder (about 10 seconds, needs the labs' data folders):
    .venv/bin/python scripts/heavy.py .venv/bin/python -W ignore scripts/research/round21/wire_filing_drift_fast.py [scratch folder]

The live form: round 20's 12 models as they are on disk (the lab refitted them on the new fills and kept only the scores), the simple form
($50-300m, over 0.98, 21 sessions, 20 names) and the reviewer's clock, fills and hedge. Writes config/round21/filing_drift_fast.json."""

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else None
os.chdir(ROOT / "scripts/research/round21/review_filing_drift_2")
sys.path[:0] = [".", str(ROOT / "src")]
from attack import *  # the reviewer's simulator and tables; reads files by paths relative to its folder

WHEN = {1: "always", 2: "trail21", 3: "trail63", 4: "trail126", 5: "<200d"}


def january(B, year, first=2015):
    """The reviewer's choice for `year`: the hedge version with the best Sharpe from `first` to the end of the year before."""
    m = (yr >= first) & (yr < year)
    return int(np.argmax(B[:, m].mean(1) / B[:, m].std(1)))


def live_tables():
    """Every report with the reviewer's fills and round 20's scores, the autumn of 2026 included (round 20's live scores)."""
    old = np.load(LD / "sc_base_full3.npz")["grand"].astype("f8")
    assert (np.load(LD / "ev_base.npz")["j"] == L["j"]).all()
    return autumn(L, old)


def at_next_open(inv, w, prices, fee=.0005, borrow=.003):
    """The hedge as it can be done: known in the evening, changed at the next open. `w`: the version's share by session, for that session."""
    i, h, out = prices.reindex(pd.to_datetime(days)), 0., np.zeros(T)
    o, c, p, d = (i[k].to_numpy() for k in ("open", "close", "prev", "div"))
    for t in range(1, T):
        if not np.isfinite(p[t]):
            continue
        night = -h * ((o[t] + d[t]) / p[t] - 1)
        h *= o[t] / p[t]
        to = w[t] * inv[t - 1]
        out[t] = night - to * (c[t] / o[t] - 1) - abs(to - h) * fee - to * borrow / 252
        h = to * c[t] / o[t]
    return out


if __name__ == "__main__":
    B = np.load("data/attack.npz")["B"]  # the reviewer's 11 hedge versions on the reviewed book
    pick = {str(y): WHEN[(january(B, y) - 1) % 5 + 1] if january(B, y) else "never" for y in (2026, 2027)}
    share = {str(y): 0.0 if not january(B, y) else .5 if january(B, y) < 6 else 1. for y in (2026, 2027)}
    print("hedge picks", {y: (share[y], pick[y]) for y in pick})
    tab2, old = live_tables()
    r_, inv_, _, M, _, TR = go("five versions, round 20's scores as on disk", tab2, old)
    i, eo = tab(tab2, old)
    hs = tab2["hs"].astype("f8")
    base = (tab2["px"] >= 2) & (hs < .015) & (i >= 0) & np.isfinite(old)
    k = np.flatnonzero(base & (tab2["mc"] >= 5e7) & (tab2["mc"] < 3e8) & (old > .98))
    x, inv, tr = book(R, tab2["j"].astype(int)[k], i[k], eo[k], old[k], hs[k] + .0005, 21, 20)
    show("SIMPLE, live form, plain", x)
    m = yr >= 2016
    won = np.array([b for a, b, c in tr if yr[i[k][a]] >= 2016])
    print("trades", len(won), "won", (won > 0).mean().round(3), "mean", won.mean().round(4), "median", np.median(won).round(4))
    o, C, B2 = hedge_chain(x, inv, iwm, spy)
    show("SIMPLE, hedged at the reviewer's close", o)
    print("its own January picks", {y: HN[january(B2, y)] for y in range(2016, 2028)})
    from lemma.forwardtest import stock_book as sb
    f = sb.yahoo(["IWM"], pd.Timestamp("2009-12-01"))["IWM"]
    W = hedges(iwm, spy)
    late = [x + at_next_open(inv, w, f) for w in W]
    show("SIMPLE, hedged at the next open, always trail126", late[9])
    q = x.copy()
    for y in C:
        q[yr == y] = late[C[y]][yr == y]
    show("SIMPLE, hedged at the next open, January picks", q)
    for cost, name in ((2., "2x costs"),):
        y2, inv2, _ = book(R, tab2["j"].astype(int)[k], i[k], eo[k], old[k], (hs[k] + .0005) * cost, 21, 20)
        show("SIMPLE plain " + name, y2)
    y2, *_ = book(R, tab2["j"].astype(int)[k], i[k], eo[k] * (1 + 2 * hs[k]), old[k], hs[k] + .0005, 21, 20)
    show("SIMPLE plain, three half-spreads at the open", y2)
    (ROOT / "config/round21/filing_drift_fast.json").write_text(json.dumps(
        {"source": "scripts/research/round21/wire_filing_drift_fast.py: the reviewer's January choice of the IWM hedge",
         "hedge": {y: {"share": share[y], "when": pick[y]} for y in pick}}, indent=1) + "\n", encoding="utf-8")
    if OUT:
        k0 = k[i[k] >= np.searchsorted(days, np.datetime64("2026-01-02"))]
        y2, inv2, tr2 = book(R, tab2["j"].astype(int)[k0], i[k0], eo[k0], old[k0], hs[k0] + .0005, 21, 20, start="2026-01-02")
        np.savez(OUT / "sim.npz", days=days, plain=y2, inv=inv2, hedged=y2 + at_next_open(inv2, W[9], f), i=i[k0], eo=eo[k0], score=old[k0], hs=hs[k0],
                 sym=YS[tab2["j"].astype(int)[k0]].astype(str), s=(tab2["a"].astype(int) + 1)[k0], opn=tab2["opn"][k0], trades=len(tr2))
