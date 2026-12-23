from wkd2 import *
ix, P = load(); d, r = sim(P, ix, .04, "dev", 61); r["type"] = r.s.map(meta); r = r.sort_values("r"); f = lambda q: " ".join(f"{a.s[:-4]}({a.type[:2]}) {str(a.w)[5:10]} h{a.h} dev{a.dev*100:+.0f}% {a.r*100:+.0f}%," for a in q.itertuples())
print("best:", f(r[::-1][:22])); print("worst:", f(r[:16])); print("by type", r.groupby("type").r.agg(["size", "mean"]).round(3).to_dict("index")); print("by name", r.groupby("s").r.agg(["size", "sum"]).sort_values("sum")[::-1].head(12).round(2).to_dict("index")); print("side", r.groupby("sg").r.agg(["size", "mean"]).round(3).to_dict("index"))
o, c = P["o"], P["c"]; j = np.log(o.shift(-1)/c); big = j.stack(); big = big[big.abs() > .12]; print("jumps between bars above 12%:", len(big), [(s[:-4], str(t)[5:16], round(v, 2)) for (t, s), v in big.items()][:20])
x = np.log(c/c.shift(1)).stack(); x = x[x.abs() > .3]; print("hourly moves above 30%:", [(s[:-4], str(t)[5:16], round(v, 2)) for (t, s), v in x.items()][:25])
