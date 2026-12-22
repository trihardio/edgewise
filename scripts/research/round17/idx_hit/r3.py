"""Route 3 (crash rebounds in Rp 20 bn+ stocks), route 6 (IHSG pullback, buy leaders): forward map, then two exits. r3.py 3|6"""
from part import *
m, f, P = setup(); U, k, g = facts(m, f, P); C, Cf = m["C"], m["Cf"]; idx = P["idx"]; O = P["O"]; b5 = m["br50"].to_numpy(); X = m["X"]; rows, mp = [], []
quick = dict(sl=4, f1=1, tp1=2, T=20, buystop=False); slow = dict(sl=5, f1=.5, tp1=2, T=120, buystop=False)
Of = pd.DataFrame(O).bfill(limit=5).to_numpy(); n = len(O)
def go(nm, S, e2=(("tp2,T20", quick), ("half2,T120", slow))):
    F = fills_open(P, S, START, END)
    if len(F) < 40: mp.append(dict(name=nm, n=len(F))); return
    j, t, e = (np.array([x[q] for x in F]) for q in range(3)); o = odd(idx[e]); r = dict(name=nm, n=len(F), days=len(set(t)))
    for h in (3, 5, 10, 20):
        v = 100 * (Of[np.minimum(e + h, n - 1), j] / O[e, j] - 1); r[f"o{h}"], r[f"e{h}"] = np.nanmean(v[o]), np.nanmean(v[~o])
    mp.append(r)
    for en, E in e2: rows.append(line2(f"R{sys.argv[1]} {nm} {en}", P, F, **E)[0])
if sys.argv[1] == "3":
    r1 = Cf / Cf.shift(1) - 1; r3 = Cf / Cf.shift(3) - 1; big = U["20bn"]
    for gn, q in (("br>.3", b5 > .3), ("br>.4", b5 > .4), ("bull", g["bull"])):
        for nm, S in (("1d<-7%", r1 < -.07), ("1d<-10%", r1 < -.10), ("1d<-15%", r1 < -.15), ("3d<-12%", r3 < -.12), ("3d<-18%", r3 < -.18), ("3d<-3ATR", r3 < -3 * f["vol60"] * 3 ** .5), ("1d<-4sd", r1 < -4 * f["vol60"])):
            go(f"{nm} {gn}", (S & big).to_numpy() & q[:, None])
else:
    dn = X.diff() < 0; d2 = dn & dn.shift(1, fill_value=False); d3 = d2 & dn.shift(2, fill_value=False); d4 = d3 & dn.shift(3, fill_value=False); f5 = X / X.rolling(5).max() - 1
    calm = pd.DataFrame(P["a14"], C.index, C.columns).rolling(250, min_periods=200).rank(pct=True) < .67; L = leaders(f, U["1bn"])
    for nm, D in (("IHSG 3 down", d3), ("IHSG 4 down", d4), ("IHSG -2% off 5d high", f5 < -.02), ("IHSG -3.5% off 5d high", f5 < -.035)):
        first = D & ~D.shift(1, fill_value=False)
        for ln in ("m252t20", "smooth20", "hi90"): go(f"{nm} {ln}", (L[ln] & calm).to_numpy() & (first.to_numpy() & g["bull"])[:, None])
print(pd.DataFrame(mp).round(2).to_string(index=False)); show(rows, "name n win be net p5 net2x win_o net_o win_e net_e p5m days".split())
