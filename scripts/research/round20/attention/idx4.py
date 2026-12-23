"""Look inside the best IDX versions: the trades that made 2021 and 2025, and how much is left without the biggest ones."""
from idx3 import *
for ev, at, th, ex, H, S in (("new250", "a3", .8, "ma20", 0, 5), ("new250", "yoy28", .8, "ma20", 0, 10), ("new250", "mix", .6, "ma20", 0, 10)):
    x, tr, _ = sim(EV[ev] & (A[at] > th), A[at], H, S, ex, detail=True); t = pd.DataFrame(tr, columns=["i", "o", "j", "r"]); t["y"] = idx.year[t.i]; t["s"] = [cols[j] for j in t.j]; show(f"{ev} {at}>{th} {ex} S{S}", x, 245)
    print(f"trades {len(t)} win {100 * (t.r > 0).mean():.0f}% mean {100 * t.r.mean():.1f}% median {100 * t.r.median():.1f}% hold {(t.o - t.i).median():.0f} | per year mean% " + " ".join(f"{y % 100}:{100 * g.r.mean():.1f}({len(g)})" for y, g in t.groupby("y")))
    b = t.nlargest(9, "r"); print("best:", " ".join(f"{s} {idx[i].date()}>{idx[o].date()} {100 * r:+.0f}%" for s, i, o, r in zip(b.s, b.i, b.o, b.r))); print("names", t.s.nunique(), "share of summed gains from the best 10:", round(t.nlargest(10, "r").r.sum() / t.r.sum(), 2), flush=True)
    cut = t.nlargest(5, "r"); ban = np.ones((T, N), bool)
    for i, o, j in zip(cut.i, cut.o, cut.j): ban[i - 1:o, j] = False
    show("  the same without its 5 best trades", sim(EV[ev] & (A[at] > th) & ban, A[at], H, S, ex), 245)
