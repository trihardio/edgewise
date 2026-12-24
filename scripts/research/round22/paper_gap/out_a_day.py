"""Flow Book: money per coin in the ledger against the rebuilt weights.  A coin whose gap equals its own result of one day was out of the book that day."""
import env, pandas as pd, numpy as np, sim
L = env.ledger("flow_book"); W = pd.read_parquet(env.HERE / "data/w_flow_book.parquet").fillna(0.); W.columns = [int(c) for c in W.columns]
D = L["days"]; t = [d["t"] for d in D]; e = [d["equity"] for d in D]; print([(d["day"], round(d["equity"]), round(d.get("cost", 0), 2)) for d in D])
end = L["last"]; P = [sim.px(x) for x in (t[1], t[2], t[3])] + [sim.px(end)]
seg = {}
for k, day in ((1, 22), (2, 23)):
    w = W[day]; q = w * e[k] / P[k - 1].reindex(w.index); a, b = t[k], t[k + 1]
    seg[day] = q * (P[k].reindex(w.index) - P[k - 1].reindex(w.index)) - pd.Series({s: q[s] * sim.fund(s, a, b) for s in w.index}); print(day, "rebuilt day result", round(float(seg[day].sum()), 1), "ledger price+funding", {k2: D[k + 1].get(k2) for k2 in ("price", "funding", "cost")})
w = W[22]; q = w * 1e5 / sim.px(sim.D0).reindex(w.index); seg[21] = q * (P[0].reindex(w.index) - sim.px(sim.D0).reindex(w.index)) - pd.Series({s: q[s] * sim.fund(s, sim.D0 - 1, t[1]) for s in w.index})
x = pd.DataFrame(seg); x["ledger"] = pd.Series(L["coins"]).reindex(x.index); x["w22"], x["w23"], x["w24"] = W[22], W[23], W[24]; x["gap"] = x.ledger - x[21] - x[22] - x[23] + 1e5 * W[22].abs() * .0013
print("sum of the gaps", round(float(x.gap.sum()), 1)); print(x.reindex(x.gap.abs().sort_values(ascending=False).index).head(14).round(3).to_string())
print("coins in the ledger not in the rebuilt weights", sorted(set(L["coins"]) - set(W.index)), "held", sorted(set(L["positions"]) - set(W.index)))
z = x[(x[23].abs() > 8)]; print("coins whose gap is close to minus their own result of 23 December:"); print(z[((z.gap + z[23]).abs() < .35 * z[23].abs())].round(3).to_string())
