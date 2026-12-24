"""The picks as one account, old ranking against new, in the same simulator. book2.py main | exits"""
from final import *
import book as K; from book import run, show
NEWO = top(NEW, L); TOP10 = top(NEW, L, 10); ROLL = np.load(D / "rolling_40.npy"); gate40 = (M["breadth"] >= .4)[:, None]
def main():
    S = {}
    def go(n, o, **kw): S[n] = run(o, start=2015, **kw); show(n, S[n])
    for n, o in (("app", APP), ("new", NEWO), ("rolling", ROLL)):
        go(f"{n}, 60 parts, repeats", o); go(f"{n}, 20 names", o, size=1 / 20, skip=True); go(f"{n}, 10 names", o, size=1 / 10, skip=True)
        go(f"{n}, 20 names, breadth 40", np.where(gate40, o, -1), size=1 / 20, skip=True); go(f"{n}, 20 names, 2x costs", o, size=1 / 20, skip=True, cx=2.)
    go("new, 20 names, kept while in best ten", NEWO, size=1 / 20, skip=True, ext=TOP10); go("rolling, 20 names, a day late", ROLL, size=1 / 20, skip=True, delay=1); go("rolling, 20 names, Rp 1 bn", ROLL, size=1 / 20, skip=True, cap=1e9)
    pd.DataFrame(S).to_parquet(D / "books.parquet"); g = np.random.default_rng(5); u = []; strong = (M["c"] >= .8) & L
    for _ in range(20):
        R = np.empty(strong.shape, "float32")
        for m in np.unique(MO): d = MO == m; R[d] = g.random(N)
        s = K.stat(run(top(np.where(strong, R, np.nan), L), start=2015, size=1 / 20, skip=True)); u.append((s["cagr"], s["sharpe"]))
    print("random names of the strongest fifth, 20 accounts: a year mean", np.mean(u, 0).round(2), "best", np.max(u, 0).round(2))
def exits():
    for h in (5, 10, 20, 40, 60): show(f"new, hold {h}", run(NEWO, h, 1 / 20, start=2015, skip=True))
    for s in (.08, .12, .2): show(f"new, hold 20, sold under -{100 * s:.0f}%", run(NEWO, 20, 1 / 20, start=2015, skip=True, stop=s))
    for s in (.1, .2): show(f"new, hold 60, trailing {100 * s:.0f}%", run(NEWO, 60, 1 / 20, start=2015, skip=True, trail=s))
if __name__ == "__main__": {"main": main, "exits": exits}[sys.argv[1]]()
