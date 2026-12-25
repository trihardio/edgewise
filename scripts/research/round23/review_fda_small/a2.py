from sim import *
g = pd.read_parquet(ME / "data/evA.parquet"); g["yr"] = days[g.k.values].astype("datetime64[Y]").astype(int) + 1970
b = (g.p0 >= 1) & g.mc.between(2e7, 2e9) & (g.op >= 1) & (g.dv >= 3e5) & (g.gap <= -.1)
for nm, m in (("clean morning", g.clean), ("any clean filing", g.any_good)):
    e = g[b & m].copy(); print(nm, len(e), e.j.nunique(), "fee>50%", (e.fee > .5).sum()); e["size"] = .0125 * ((e.gap <= -.1).astype(int) + (e.gap <= -.15) + (e.gap <= -.2) + (e.gap <= -.3)); f = e[e.fee <= .5]
    show(nm, run(f)); show(" 2x costs+borrow", run(f, mult=2, feemult=2)); 
    if nm[0] == "c": A_ = run(f); show(" first close", run(f, entry="close")); show(" no hedge", run(f, hedge=False)); show(" fee cap off", run(e)); show(" entry 1% worse", run(f, slip=.01)); A_[1].to_parquet(ME / "data/trA.parquet"); np.savez(ME / "data/rA.npz", r=A_[0], t0=A_[2], g=A_[3]); print("gross", A_[3].mean())
