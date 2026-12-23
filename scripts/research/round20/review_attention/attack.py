"""Variants of the joined book: no attention, late, 2x cost, buy and hold, dollars and rupiah, alpha."""
from joint import *
V = {m: rd(f"luck_{m}_x") for m in ("idx", "coin", "us")}; own = lambda x, y0: (x[str(y0):].dropna(), {y: x.dropna() for y in range(2019, 2027)}); F0 = {"idx": 2019, "coin": 2022, "us": 2019}
J = lambda d, **k: join({m: own(s, F0[m]) for m, s in d.items()}, vol_own=False, **k)[0]
pk = lambda c: {m: V[m][c] for m in V}; R = {}
for c in ("real", "none", "late", "cost2"): R[c] = J(pk(c)); line(f"joined, {c}", R[c], 261)
for m in V: R["swap " + m] = J({**pk("real"), m: V[m]["none"]}); line(f"joined, {m} without attention", R["swap " + m], 261)
# buy and hold of the markets, same money rule
D19 = RS / "round19/idx52w/data"; rc = lambda p: pd.read_csv(p); 
for n in ("jkse", "spy", "btc", "ecb"): x = rc(D19 / f"{n}.csv"); print(n, list(x.columns)[:8], x.iloc[-1].to_list()[:6])
