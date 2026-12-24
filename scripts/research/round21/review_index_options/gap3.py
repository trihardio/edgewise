"""Input by input against the lab (its modules are imported read-only)."""
import sys, os; sys.dont_write_bytecode = True
from rebuild import *
import rebuild as B
Z = pd.read_pickle(D / "rebuild.pkl"); idx, close = Z["idx"], Z["close"]; mine_v, mine_c, fut, al = Z["v"], Z["c"], Z["fut"], Z["allowed"]
sys.path.insert(0, str(HERE.parent / "index_options")); sys.argv = ["x"]; import final as F
P = F.P; j = idx.intersection(P.index); print("days mine not lab since 2006", list(idx.difference(P.index)[-5:]), "lab not mine", list(P.index[P.index >= "2006-09-01"].difference(idx))[:8])
t0 = "2006-09-01"
for a, b in (("SC21", "c21"), ("SC63", "c63"), ("COR1M", "cor1m"), ("COR3M", "cor3m"), ("mean4", "mean4")):
    for w in F.WIN:
        d = (F.RC[(a, w)].reindex(j) - mine_c[b][w].reindex(j))[t0:]; print(a, w, "gap mean", round(d.abs().mean(), 4), "max", round(d.abs().max(), 3), "lab nan", int(F.RC[(a, w)].reindex(j)[t0:].isna().sum()), "mine nan", int(mine_c[b][w].reindex(j)[t0:].isna().sum()))
for w in F.WIN: d = (F.RV[w].reindex(j) - mine_v[w].reindex(j))[t0:]; print("VIX", w, round(d.abs().mean(), 4), round(d.abs().max(), 3))
cols, WW, XX, ix = F.versions(); print("lab signal days/mine", ix[0], ix[-1], len(ix))
key = {("SC21" if m == "c21" else "SC63" if m == "c63" else m.upper() if m != "mean4" else m, w, vs * 1, vl, cs, cl, s): k for k, (w, m, vs, vl, cs, cl, s) in enumerate(Z["names"])}
o = np.array([key[(c, w, vs, vt, cs, ct, d)] for (w, c, vs, vt, cs, ct, d) in cols]); a = idx.get_indexer(ix); ok = a >= 0
M = Z["S"][a[ok]][:, o].T; print("signals equal", (M == WW[:, ok]).mean())
# lab's signals through my chooser, and mine through the lab's returns
T = np.zeros_like(Z["S"]); T[a[ok]] = WW[:, ok].T[:, np.argsort(o)].astype("int8")
lw = pd.read_csv(HERE.parent / "index_options/data/weight_published.csv", index_col=0, parse_dates=True)["weight"]
def show(n, W): r, _ = book(W, fut, close); print(n, stats(r), "weight corr", round(W.clip(lower=0).round(1).reindex(lw.index).corr(lw), 4), years(r["2017":"2022"]))
show("lab signals, my chooser", choose(T, al, fut, idx)[0])
show("lab signals, my chooser, lab futures", choose(T, al, P.vx.reindex(idx), idx)[0])
L_ = F.K.H if hasattr(F.K, "H") else None
