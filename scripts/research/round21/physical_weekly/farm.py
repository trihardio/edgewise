"""Grain flow onto farm shares, funds and money: who earns when the grain leaves?"""
from others import *
X = pd.read_pickle(D / "crops2.pkl")["flow, inspections until sales exist"].astype(float); F = pd.read_pickle(D / "crops.pkl")
def sd(nm, f, names, sign=1, fam="farm shares"):
    r = basket(names).rename("x").to_frame(); f = (sign * f).reindex(SD).ffill(limit=5).rename("x").to_frame(); return test(fam, nm, f, ret=r, cost=pd.DataFrame(.0016, SD, ["x"]), hold=pd.DataFrame(.01 / 252, SD, ["x"]))
al = unit(X.mean(axis=1)); vol26 = unit(F["insp 26w"].astype(float).mean(axis=1)); ch = unit(F["insp China 13w"].astype(float).mean(axis=1))
for nm, n in dict(traders=["ADM", "BG", "ANDE"], machines=["DE", "AGCO"], fertilizer=["CF", "MOS", "NTR", "IPI"], barges=["KEX"], rails=["UNP", "CNI", "CP", "CSX", "NSC"], meat=["TSN", "PPC", "HRL", "SEB"], ethanol=["GPRE", "REX", "ALTO"]).items():
    for sn, s in (("flow", al), ("inspections 26w", vol26), ("China 13w", ch)): sd(f"{sn} to {nm}", s, n)
