"""Step 3: every other book on top of the changed six (or in the place of its twin), crypto at 1x and 2x. First those that run on paper today, then `later`."""
from mix22 import *
R, R2, T, D = data(); rows = []; b = {f: row(R, R2, D, T, "changed six", N6, fc=f) for f in (1., 2.)}; sw = lambda n, *a: [x for x in N6 if x not in a] + [n]
old = [n for n in OLD if n in T.index and not any(n in F and set(F) & set(N6) for F in FAMILY) and n not in ("leaders", "pyramid", "nrank", "state", "rescue", "venue", "crashnet", "listing1", "six", "btc4", "slowidr", "slowusd", "macro", "tcarry", "grain", "farm", "myq", "hkq", "sgq", "calmnot", "reportv", "drain", "etf", "wcoin", "widx", "wus", "paper", "phys", "carry", "picker", "engineA")]
now = [("+ " + n, sw(n)) for n in old + ["venue_new", "crash_new", "leaders_r", "pyramid_r", "nrank_r", "state_r", "rescue_r"]] + [("ninelist_r for Vote", sw("ninelist_r", "vote_new1")), ("ninelist_r for Vote and Three", sw("ninelist_r", "vote_new1", "three_new")), ("leaders_r for Vote", sw("leaders_r", "vote_new1")), ("pyramid_r for Three", sw("pyramid_r", "three_new"))]
later = [("+ " + n, sw(n)) for n in NAMES if WHEN[n] == "later" and n not in ("crowdf", "wsnap2", "scare", "notice")] + [("newthree for Vote", sw("newthree", "vote_new1")), ("yhl for Vote", sw("yhl", "vote_new1")), ("strongest for Engine A", sw("strongest", "engineA")), ("crowdf for lean", sw("crowdf", "lean_two"))]
for k, z in (("now", now), ("later", later)):
    for n, m in z:
        o = dict(when=k, book=n, own_plan=round(100 * float(T.plan[m[-1]]), 1))
        for f in (1., 2.): r = row(R, R2, D, T, n, m, fc=f); g = gain(r["x"], b[f]["x"]); o |= {f"{q}@{f:.0f}x": v for q, v in dict(yr=r["yr"], dd=r["dd"], plan=r["plan"], bad=r["bad"], half=r["half"], added=added(r, b[f]), gain=g["gain"], t=g["t"]).items()}
        rows.append(o)
q = pd.DataFrame(rows).sort_values(["when", "added@2x"], ascending=[False, False]); q.to_csv(P / "add_one.csv", index=False); print({f: (v["yr"], v["sr"], v["dd"], v["plan"], v["bad"], v["half"]) for f, v in b.items()})
print(q[q.when == "now"].to_string(index=False)); print(q[q.when == "later"].to_string(index=False))
