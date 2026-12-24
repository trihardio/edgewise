"""First pass: rebuild both claims from the text. Saves arrays for later passes."""
from vb import *
tab = sys.argv[1]; nets = sys.argv[2].split(","); tag = f"{tab}_{sys.argv[2].replace(',', '')}"
t = Table(tab, nets)
B = Book(t); print("picked neural 2011", B.PNk.get(2011), "2020", B.PNk.get(2020))
for n, off, plan in (("new: five days, planned", range(5), True), ("five days, held (one session late)", range(5), False)):
    W = B.target(plan); R, b, ch = bandrun(t, W); show(n + ", band by year", t.account(W, b), t); show(n + ", band 1%", R[0], t); show(n + ", band 3%", R[4], t)
    if plan: print("bands", ch); np.savez(ME / f"data/new_{tag}.npz", W=W.astype("float32"), b=b, R=R); np.save(ME / f"data/newret_{tag}.npy", t.account(W, b)["ret"])
B1 = Book(t, offs=[0]); W = B1.target(False); show("old Vote Book: one day, held, band 1%", t.account(W, .01), t); np.save(ME / f"data/oldret_{tag}.npy", t.account(W, .01)["ret"]); np.save(ME / f"data/oldW_{tag}.npy", W.astype("float32"))
W = B1.target(True); R, b, ch = bandrun(t, W); show("one day, planned, band by year", t.account(W, b), t); show("one day, planned, band 1%", R[0], t)
# Neural Three
v = (1, 3, 4, 0); PL = np.zeros((t.T, t.N)); on = np.ones(t.T, "uint8"); r1 = []
for o in range(5): r1.append(t.voter(1, v, off=o, W=PL, on=on, w=.2, sized=0))
z = 0 * t.rate; q = t.account(PL, .02, rate=z, cmax=1 / 3 + 1e-9); show("Neural Three x5 netted, 2% band", q, t); np.save(ME / f"data/n3ret_{tag}.npy", q["ret"]); np.save(ME / f"data/n3W_{tag}.npy", PL.astype("float32"))
for o in range(5): show(f"  single, start day {o}", r1[o], t)
show("  five separate accounts (mean return)", np.mean(r1, 0), t)
