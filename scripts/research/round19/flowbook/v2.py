"""Flow Book v2: the average of every cell of the grid (no cell is picked), plus the frozen trend book as a second engine."""
from core import *
import sys
SETS = {"live": ["flow7", "carry3"], "flow": ["flowM"], "fc": ["flowM", "carryM"], "fco": ["flowM", "carryM", "flowOI"],
        "fr": ["flowM", "crowd"], "fcr": ["flowM", "carryM", "crowd"], "all": ["flowM", "carryM", "crowd", "flowOI"]}
UNI = {40: 1 / 2 * 1 / 3 + 1 / 3 * 1 / 3, 80: 1 / 6 + 1 / 9 + 1 / 3, 150: 1 / 9}      # shares of 40+80, 40+80+150 and 80 alone
HOLDS = {7: 1 / 4, 14: 1 / 4, 5: 1 / 6, 10: 1 / 6, 20: 1 / 6}
QS = (.1, .2, .3)


def book_v2(P, G=None, score=None):
    G, out = G or Sig(P), 0
    for top, wt in UNI.items():
        raw_ = 0
        for s in SETS.values():
            S = G(s, top) if score is None else score(s, top)
            for q in QS:
                raw_ = raw_ + fifths(P, S, q)
        raw_ = raw_ / len(SETS) / len(QS)
        out = out + wt * sum(w * hold(raw_, H) for H, w in HOLDS.items())
    return out


def trend(P):
    """src/edgewise/forwardtest/trend_book.py weights, on this panel."""
    sys.path.insert(0, str(ROOT / "src"))
    from edgewise.forwardtest import trend_book as tb
    f = lambda d: d.set_axis([k.split(":")[1] for k in P.cols], axis=1)  # noqa: E731
    return tb.weights(f(P.c), f(P.rank), f(P.age)).set_axis(P.cols, axis=1)


if __name__ == "__main__":
    P = Panel(); T = book_v2(P); Q = trend(P)
    T.astype(np.float32).to_parquet(HERE / "data/T_v2.parquet"); Q.astype(np.float32).to_parquet(HERE / "data/T_trend.parquet")
    b = pd.read_parquet(HERE / "data/base_T.parquet")
    S0 = "2022-01-01"
    print("weights add to", sum(UNI.values()), sum(HOLDS.values()), "gross v2", T.abs().sum(axis=1)["2022":].mean().round(2), "trend", Q.abs().sum(axis=1)["2022":].mean().round(2), "names", (T["2022":].abs() > 1e-4).sum(axis=1).mean())
    for nm, X in (("live", b), ("v2", T), ("trend", Q), ("v2+trend", T + Q)):
        for how, x in (("", pnl(P, X)), ("maker", pnl_maker(P, X)), ("2x", pnl(P, X, 2)), ("1 day late", pnl(P, X, lag=2))):
            line(f"{nm} {how}", x, "v2", S0)
