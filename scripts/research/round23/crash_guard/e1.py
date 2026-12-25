"""What the two books really lose inside each cascade, minute by minute. sum = the two books added up as round 22 does; net = one account."""
from cas import *
Wf, Wl, Wb = (np.load(D / f"W_{k}.npy") for k in ("flow", "lean", "leanB")); Wl = np.where((np.abs(Wl).sum(1) > .2)[:, None], Wl, Wb); rows = []
for f in sorted((D / "m1").glob("*_klines.npz")):
    d = f.name[:10]; j, lo, hi, c = day(d); a, b = AF * held(Wf, d)[j], AL * held(Wl, d)[j]; w = a + b; A2 = read(a, lo, hi, c)["A"] + read(b, lo, hi, c)["A"]
    rows.append(dict(d=d, n=int((abs(w) > 1e-6).sum()), gross=abs(a).sum() + abs(b).sum(), net_gross=abs(w).sum(), Asum=A2, **read(w, lo, hi, c)))
x = pd.DataFrame(rows).set_index("d"); x.to_csv(H / "e1_cascades.csv"); q = x.copy(); q.iloc[:, 3:] *= 100; print(q.round(2).round({k: 1 for k in q.columns[3:]}).to_string()); print("mean", (100 * x.iloc[:, 1:].mean()).round(1).to_dict())
