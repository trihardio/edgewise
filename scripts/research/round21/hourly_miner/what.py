"""Which facts and holds the picks use (cost weight 0.2 and 1, top 100 of each January), against their share of the formulas drawn."""
from pick import *
from collections import Counter
P = Meta(); n = len(P.names); base, got, hold, st, bst = Counter(), Counter(), Counter(), Counter(), Counter()
for a in sys.argv[1:]:
    k, s = a.split(":"); F, G, C = load(k, int(s), 0, 0, 99999)
    for f in F: base.update({P.names[x[1]] for x in f[0] if x[0] == 0}); bst.update({P.states[x[1]] for x in f[0] if x[0] in (O["SOFF"], O["SFLIP"], O["SPICK"])})
    for Y in range(2022, 2027):
        for i in choose(G, C, pd.Timestamp(f"{Y}-01-01"), 1.)[1][:100]: got.update({P.names[x[1]] for x in F[i][0] if x[0] == 0}); st.update({P.states[x[1]] for x in F[i][0] if x[0] in (O["SOFF"], O["SFLIP"], O["SPICK"])}); hold.update([F[i][3]])
r = pd.Series(got) / sum(got.values()) / (pd.Series(base) / sum(base.values())); print("picked against drawn:", r.dropna().sort_values(ascending=False).round(1).head(14).to_dict(), "least:", r.fillna(0).sort_values().round(1).head(10).to_dict()); print("states:", (pd.Series(st) / sum(st.values()) / (pd.Series(bst) / sum(bst.values()))).sort_values(ascending=False).round(1).to_dict()); print("hold hours of picks", dict(hold))
