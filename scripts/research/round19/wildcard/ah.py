"""A-H pairs: weekly rank of the H share's 60-day z-score of its log discount to the A share. Prices from Yahoo, adjusted."""
import numpy as np, pandas as pd, yh
L = """0939/601939 1398/601398 3988/601988 1288/601288 3968/600036 2318/601318 2628/601628 2601/601601 1336/601336 6030/600030 6886/601688 1776/000776 6066/601066 3908/601995 2611/601211 6881/601881 6178/601788 3958/600958 1988/600016 0998/601998 6818/601818 3328/601328 1658/601658 0386/600028 0857/601857 1088/601088 1898/601898 1171/600188 0914/600585 2600/601600 0358/600362 2899/601899 3993/603993 1787/600547 0347/000898 0323/600808 1033/600871 2883/601808 0338/600688 1211/002594 2333/601633 2238/601238 2338/000338 0038/601038 1766/601766 0390/601390 1186/601186 1800/601800 1618/601618 3969/688009 2727/601727 1072/600875 0902/600011 0991/601991 1071/600027 2208/002202 1816/003816 0753/601111 0670/600115 1055/600029 1919/601919 2866/601866 1138/600026 0548/600548 0177/600377 0995/600012 0107/601107 0525/601333 0763/000063 6869/601869 0981/688981 1347/688347 6160/688235 1877/688180 2359/603259 3759/300759 3347/300347 6127/603127 2196/600196 2607/601607 0874/600332 1513/000513 3606/600660 0168/600600 6690/600690 1157/000157 0187/600860 2202/000002 6806/000166 1375/601375 2880/601880 6198/601298 3369/601326 1772/002460 9696/002466 6865/601865 1108/600876 2016/601916 1963/601963 6196/002936 3618/601077 6099/600999 0568/002490 0317/600685 1053/601005 1528/601828 2009/601992 0588/601588 1812/000488""".split()
H, A, OP, V = {}, {}, {}, {}
for q in L:
    h, a = q.split("/"); h, a = yh.get(h + ".HK", "ah"), yh.get(a + (".SS" if a[0] == "6" else ".SZ"), "ah")
    if h is None or a is None: continue
    H[q], A[q], OP[q], V[q] = h.adj, a.adj, h.open * h.adj / h.close, h.volume * h.close
fx = (yh.get("HKD=X", "ah").close / yh.get("CNY=X", "ah").close)
H, A, OP, V = (pd.DataFrame(x) for x in (H, A, OP, V)); H = H[H.index >= "2008-01-01"]; A = A.reindex(H.index).ffill(limit=10); OP, V = OP.reindex(H.index), V.reindex(H.index); fx = fx.reindex(H.index, method="ffill")
prem = np.log(A).add(np.log(fx), axis=0) - np.log(H); r = (OP.shift(-1) / OP - 1).clip(-.5, .5)
liq = V.rolling(60).median() > 5e6; F = {f"z{n}": (prem - prem.rolling(n).mean()) / prem.rolling(n).std() for n in (20, 60, 250)}; F["chg5"] = prem - prem.shift(5); F["A5"] = np.log(A / A.shift(5)); F["A20"] = np.log(A / A.shift(20)); F["H5"] = -np.log(H / H.shift(5))
print(H.shape, liq.sum(axis=1).iloc[::500].tolist())
for k, f in F.items():
    f = f.where(liq & A.notna()); rk = f.rank(axis=1, pct=True)
    for hold in (5, 20):
        w = (rk > .8).astype(float); w = w.div(w.sum(axis=1).replace(0, np.nan), axis=0).fillna(0).rolling(hold).mean().shift(1); s = (rk < .2).astype(float); s = s.div(s.sum(axis=1).replace(0, np.nan), axis=0).fillna(0).rolling(hold).mean().shift(1)
        b = r.where(liq.shift(1, fill_value=False)).mean(axis=1); g = (w * r).sum(axis=1) - b; c = w.diff().abs().sum(axis=1) * .0025; ls = (w * r).sum(axis=1) - (s * r).sum(axis=1); n = g - c; sr = lambda x: x.mean() / x.std() * 245 ** .5
        print(f"{k:5} hold{hold:3} long-avg gross {245*g.mean()*100:5.1f}%/y sr {sr(g):.2f} | net {245*n.mean()*100:5.1f}% sr {sr(n):.2f} | L-S gross sr {sr(ls):.2f} | net by yr " + " ".join(f"{100*v.sum():+.0f}" for _, v in n.groupby(n.index.year)))
