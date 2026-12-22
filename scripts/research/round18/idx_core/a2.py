from layers import *
import pickle
m, f, P = setup(); U = m["liq"] | m["mid"]; RR = rules(m, P, U); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2005-01-01")), len(idx); c = context(m, f, P, RR)
T = pd.concat([trades(P, R, a - 700, b).assign(rule=r) for r, R in RR.items()]); mt, coef = meta(c, P, RR, T, 2008, 2019); print("meta coef 2019", dict(zip(FE + ["alt", "calm"], coef[2019].round(3))))
o = odd(idx[a:b]); M = {"odd": o, "even": ~o}
names = ["base", "resmom>0", "resmom>.5", "size resmom cross", "cut shock 1", "cut shock .5 losers", "size resmom ramp & pyr2x1", "size resmom ramp & pyr3x1", "size resmom ramp & pyr1.5x2", "size resmom ramp & cut shock .5", "size resmom ramp & cut dist 1", "size resmom ramp & cut shock .5 & pyr2x1", "size resmom ramp & cut shock .5 & pyr1.5x2", "heat5 trail+size resmom ramp", "heat5 trail+cut shock .5"]
D = table(P, RR, c, mt, a, b, names, masks=M); D.to_csv("out/a2.csv", index=False)
