"""Route 1 map, no exits yet: gross forward return from the next open after a pullback in a leader, against the same leaders on any day."""
from sig import *
m, f, P = setup(); U, k, g = facts(m, f, P); O = P["O"]; Of = pd.DataFrame(O).bfill(limit=5).to_numpy(); idx = P["idx"]
H = (3, 5, 10, 20, 40); fwd = {h: np.vstack([Of[1 + h:], np.full((1 + h, O.shape[1]), np.nan)]) / np.vstack([O[1:], np.full((1, O.shape[1]), np.nan)]) - 1 for h in H}
inn = np.asarray(idx >= START); od = odd(idx); rows = []
for un in ("5bn", "1bn"):
    for ln, L in leaders(f, U[un]).items():
        for gn in ("bull", "br50"):
            for pn, p in k.items():
                S = (L & p).to_numpy() & g[gn][:, None] & inn[:, None]; r = dict(u=un, lead=ln, gate=gn, pb=pn, yr=S.sum() / 15)
                for h in H:
                    q = np.where(S, fwd[h], np.nan); r[f"o{h}"] = 100 * np.nanmean(q[od]); r[f"e{h}"] = 100 * np.nanmean(q[~od])
                rows.append(r)
q = pd.DataFrame(rows).round(2); q.to_csv("out/r1_map.csv", index=False)
print(q[(q.u == "5bn") & (q.gate == "bull")].drop(columns=["u", "gate"]).to_string(index=False))
