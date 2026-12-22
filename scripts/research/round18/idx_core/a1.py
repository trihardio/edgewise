from layers import *
import pickle
m, f, P = setup(); U = m["liq"] | m["mid"]; RR = rules(m, P, U); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2005-01-01")), len(idx); c = context(m, f, P, RR)
T = pd.concat([trades(P, R, a - 700, b).assign(rule=r) for r, R in RR.items()]); mt, coef = meta(c, P, RR, T, 2008, 2019); print("meta coef 2019", dict(zip(FE + ["alt", "calm"], coef[2019].round(3))))
o = odd(idx[a:b]); M = {"odd": o, "even": ~o}
names = ["base", "pyr1x1", "pyr2x1", "pyr3x1", "pyr1.5x2", "size resmom third", "size resmom ramp", "size smooth ramp", "size 3mom ramp", "size shock20", "size meta ramp", "size meta half", "size br ramp", "size atr half", "key 3mom", "key meta", "heat5 init", "heat5 trail", "heat5 trail+size 3mom ramp", "ownvol .10 60", "ownvol .15 60", "cut br.50 .5", "cut br.40 .5", "cut br.40 1", "cut dist 1", "cut shock .5", "block shock 5"]
D = table(P, RR, c, mt, a, b, names, masks=M); D.to_csv("out/a1.csv", index=False)
print(D[D.rule == "v10"].drop(columns=["rule", "k"]).round(2).to_string(index=False))
