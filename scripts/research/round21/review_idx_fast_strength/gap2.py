"""Weekday of the weekly voters, then the lab's own stock list, breadth and prices inside my voters, one at a time."""
from gap1 import *
VB = np.minimum(np.load(R20 / "data/final_W.npz")["W"].astype("float64"), .10); LW = np.minimum(ld(R20 / "labfix/data/W_1gfix.npy"), .1); LV = ld(LAB / "data/V_fast.npy")
base = {k: F.run(v)["ret"] for k, v in (("mine", VB), ("lab", LW))}; xb = lambda r: (r - F.rate)[F.b0:].mean() / (r - F.rate)[F.b0:].std() * 243 ** .5
def one(n, F, ph=0, top=40):
    FL.set_ph(ph); X = np.stack([F.voter(v) for v in GRID]); pk = F.pick(X, top); V = F.weights(pk) * 40 / top; FW = F.fin(V); k = V[F.b0:].ravel(), LV[F.b0:].ravel()
    r = F.run(FW, cmax=.10)["ret"]; s = stat(r, F.days); t = f"{n:26} fast alone {s['cagr']:5} xb {xb(r):.2f} DD {s['dd']:4} | weights corr with lab {np.corrcoef(*k)[0, 1]:.2f} |"
    for b, W in (("mine", VB), ("lab", LW)): q = F.run(F.plus(W, FW))["ret"]; z, y = stat(q, F.days), stat(base[b], F.days); t += f" on {b} VB: {z['cagr']} ({z['cagr'] - y['cagr']:+.1f}) xb {xb(q):.2f} ({xb(q) - xb(base[b]):+.2f}) DD {z['dd']} ({z['dd'] - y['dd']:+.1f}) |"
    print(t, flush=True); FL.set_ph(0); return X, FW
if __name__ == "__main__":
    for ph in range(5): one(f"phase {ph}", F, ph)
    lph = [p for p in range(5) if (F.at("2020-01-06") + p) % 5 == (LI.searchsorted(pd.Timestamp("2020-01-06")) - LI.searchsorted(pd.Timestamp("2010-01-04"))) % 5][0]; print("lab phase in 2020 is", lph)
    U = put(np.load(NP / "U.npy")).astype(bool); a = D["pool"]; z = F.b0; print("pool both", (U & a)[z:].sum(), "only lab", (U & ~a)[z:].sum(), "only mine", (a & ~U)[z:].sum())
    D2 = {**D, "pool": U}; one("lab stock list", Fast(D2), lph)
    b = D["br"].copy(); b[ti[ti >= 0]] = np.load(NP / "br.npy")[ti >= 0]; print("breadth corr", np.corrcoef(np.nan_to_num(b[z:]), np.nan_to_num(D["br"][z:]))[0, 1]); one("lab list + breadth", Fast({**D2, "br": b}), lph)
