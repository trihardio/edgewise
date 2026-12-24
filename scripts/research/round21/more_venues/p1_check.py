"""Parity: the old venue set in p1lib.run against the reviewer's cc.run(feas=True, dead="prev")."""
import time
import p1lib as pl
cc = pl.cc
a = cc.prep(7); old = {g: cc.run(a, *g, feas=True, dead="prev") for g in ((10, 20, 0., True), (20, 10, .5, False), (10, 40, .5, True))}
print(pl.load((), gspot=False))
pl.SLIP_P.update(bn=10, by=10, hl=10); b = cc.prep(7, sv=("spot", "gs", "bs"), pv=("bn", "by", "hl"))
for g, o in old.items():
    t = time.time(); cd = pl.cands(b, g[1]); n = pl.run(b, cd, *g); print(g, "largest daily difference", float((n - o).abs().max()), pl.line("old", o)[:60], pl.line("new", n)[:60], round(time.time() - t, 1), "s")
