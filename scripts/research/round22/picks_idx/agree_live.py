"""Does newrank.live(), fed by the app's own bars, give the ranks of the research table? Three past sessions, every liquid stock."""
import sys; sys.argv = ["final.py", "order"]
from final import *
import newrank as Q
nm = np.load(D / "names.npy")
from lemma.forwardtest import idx_ban, idx_neural                   # the live voters were seeded on 22 December, after the table ends: their weights come from the table here
idx_ban._votes = lambda s: ({nm[j]: float(M["vote"][days.get_loc(s) - T0, j]) for j in np.flatnonzero(nz(M["vote"][days.get_loc(s) - T0]) > 0)}, {})
keep, real = {}, Q.rank
def spy(neural, vote, four, market): keep.update(neural=neural, market=market, **{g: four[g] for g in Q.GOALS}); return real(neural, vote, four, market)
Q.rank = spy
for day in ("2026-12-21", "2026-12-07", "2026-11-16"):
    s = pd.Timestamp(day); i = days.get_loc(s) - T0
    try: t = Q.live(s)
    except Exception as e: print(day, "live failed:", type(e).__name__, str(e)[:200]); continue
    for q, sc_ in (("neural", "n"), *((g, g) for g in Q.GOALS)): a = keep[q].copy(); a.index = [str(c).replace(".JK", "") for c in a.index]; c = a.index.intersection(nm[L[i]]); print("  ", q, "rank correlation live v table", round(float(a[c].corr(pd.Series(SC[sc_][i], nm)[c], method="spearman")), 3), end=";")
    print("  breadth live", round(keep["market"], 3), "table", round(float(M["breadth"][i]), 3))
    t.index = [str(c).replace(".JK", "") for c in t.index]; b = pd.DataFrame({"cnt": CNT[i], "score": NEW[i], "ok": L[i]}, nm); b = b[b.ok & b.score.notna()]; j = t.index.intersection(b.index); o = [nm[x] for x in top(NEW, L)[i]]
    print(day, "liquid: live", len(t), "table", len(b), "both", len(j), "| same number of votes", round(100 * float((t.votes[j] == b.cnt[j]).mean()), 1), "% | rank correlation", round(float((t.votes + t["mean"])[j].corr(b.score[j], method="spearman")), 3), "| live first six", [(n, int(v)) for n, v in t.votes.head(6).items()], "| table first three", o, "| three or more votes: live", int((t.votes >= 3).sum()), "table", int((b.cnt >= 3).sum()), "common", int(((t.votes[j] >= 3) & (b.cnt[j] >= 3)).sum()))
