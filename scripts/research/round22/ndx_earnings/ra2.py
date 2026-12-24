from lab import *
r = pd.read_parquet(D / "ra.parquet"); r = r[(r.p >= 5) & (r.mc >= 2e9) & (r.dv.fillna(2e7) >= 1e7)]; r["d1"] = r.o1; r["d5"] = r.c5 - r.gap1; r["d10"] = r.c10 - r.gap1; r["d3"] = r.c3 - r.gap1; r["thr"] = r.thru - r.gap1
r["ownz"] = (r.own / r.sd.clip(.008)).clip(-8, 8); pend = (r.since >= 35) & (r.eto <= 30); r["strong"] = r.sw * r.sz
def show(lab, s, cols=("d1", "d3", "d5", "d10")): print(f"{lab:44s} n{len(s):7d} own {100 * s.own.mean():+.2f}", " ".join("%s %+.2f(%.1f)" % (c, 100 * (u := tstat(s[c].clip(-.4, .4), s.t))[0], u[1]) for c in cols), flush=True)
for nm, u in (("NAS", r.nas), ("NYSE", ~r.nas)):
    for st, m in (("pending", pend), ("not pending", ~pend)):
        s = r[u & m & (r.wm >= .3)]
        for lo, hi in ((-9, -2.5), (-2.5, -1), (-1, 1), (1, 2.5), (2.5, 9)): show(f"{nm} {st} peers z {lo}..{hi}", s[s.sz.between(lo, hi)], ("d1", "d3", "d5", "d10") + (("thr", "x0") if st == "pending" else ()))
print("lagging: peers up/down strongly, own did not follow")
for nm, u in (("NAS", r.nas), ("NYSE", ~r.nas)):
    s = r[u & (r.wm >= .3)]
    for lab, m in (("peers up, own flat or down", (s.sz > 2) & (s.ownz < .3)), ("peers up, own up 1+", (s.sz > 2) & (s.ownz > 1)), ("peers down, own flat or up", (s.sz < -2) & (s.ownz > -.3)), ("peers down, own down 1+", (s.sz < -2) & (s.ownz < -1))): show(f"{nm} {lab}", s[m]); show(f"{nm} {lab} pending", s[m & pend[s.index]], ("d1", "d5", "thr", "x0"))
