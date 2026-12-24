"""Gate head counts: how many people hold a coin's perp, and how big they are."""
from g2 import *
LU, SU = pv("long_users"), pv("short_users"); T = (LU + SU).where(lambda v: v > 20); OI = O.where(O > 1e4); F = {}
F["users_per_vol"] = P.fact(np.log(T)) - np.log(np.where(P.med1 > 0, P.med1, np.nan)); F["oi_per_user"] = P.fact(np.log(OI / T)); F["oi_per_vol"] = P.fact(np.log(OI)) - np.log(np.where(P.med1 > 0, P.med1, np.nan))
for n in (3, 7, 14, 30):
    F[f"users_chg{n}"] = P.fact(np.log(T).diff(n)); F[f"longusers_chg{n}"] = P.fact(np.log(LU.where(LU > 10)).diff(n)); F[f"shortusers_chg{n}"] = P.fact(np.log(SU.where(SU > 10)).diff(n)); F[f"oiuser_chg{n}"] = P.fact(np.log(OI / T).diff(n))
    F[f"lsr_chg{n}"] = P.fact(np.log((LU / SU).where((LU > 10) & (SU > 10))).diff(n))
F["lsr"] = P.fact(np.log((LU / SU).where((LU > 10) & (SU > 10))))
UU = {"100": P.uni(100), "150nm": P.uni(150, memes=False)}
if __name__ == "__main__": sweep(P, "gate_head_counts", F, UU, Hs=(3, 7, 14, 28), a="2023-11-15")
