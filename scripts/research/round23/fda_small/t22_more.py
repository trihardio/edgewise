"""Two additions seen on the full sample (leads, not claims): approval wording at $20-300m companies; failure wording with an opening less than 10% lower."""
from final_book import *
from t3_miss import U_
w = pd.read_parquet(W / "e_words.parquet"); w = w[(w.p >= 1) & (w.mc >= 2e7) & (w.mc < 3e8) & ~w.er & ~(w.since <= 63) & (w.fee < .5) & (w.dv > 3e5)]; w = w[w["items"].str.contains("8.01|7.01") & ~w["items"].str.contains("1.01|3.02|5.02|5.07")]; s = set((j, k + i) for j, k in zip(a.j, a.k) for i in range(-3, 22)); w = w[[(j, k) not in s for j, k in zip(w.j, w.k)]]
f = pd.read_parquet(W / "e_union.parquet"); f = f[(f.gap > np.log(.9)) & (f.fee < .5) & (f.dv > 3e5)]; K2 = dict(cost=2, borrow=2)
for nm, q in (("approval wording, $20-300m", w), ("failure words, small gap", f)): line(q, nm, (1, 5, 10, 21, 42)); show(nm, three(q), three(q, **K2))
z = pd.concat([b, a, w, f]).sort_values("ent"); show("all four, flat 5%", three(z), three(z, **K2)); z = pd.concat([b, a, f]).sort_values("ent"); show("claim + failure words, flat 5%", three(z), three(z, **K2))
n = pd.concat([b.assign(why="bad news"), a.assign(why="approval")]); n = n[n.k >= T - 25].sort_values("k"); n["sym"] = np.load(F19 / "meta.npz")["YS"][n.j]; n["d"] = days[n.k]; print(n[["sym", "d", "why", "mc", "gap", "fee"]].round(2).to_string())
