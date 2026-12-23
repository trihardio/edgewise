"""Are the claimed holdings of 21 December what the rule gives? Last scores under the lab's own score and mine, and the state of the data on the last days."""
from book import *
sys.argv = ["x"]; sys.path.insert(0, str(R / "round20/us_arb")); import tilt as T
o = inputs(); ix = o["r"].index; c = o["r"].columns; claim = "BGR BRW CLM KYN NAC NML NMZ OIA PEO TYG".split(); pd.set_option("display.width", 200)
L = pd.DataFrame(T.ens - np.nan_to_num(T.Bf - 1) * (T.gm.to_numpy()[:, None] * .01), ix, c).where(o["elig"]); M = score(o)
for n, S in (("lab score", L), ("my score", M)):
    k = S.iloc[-6:].rank(axis=1, ascending=False); print(n, "rank, last six days"); print(k[claim].T.to_string(header=[str(d.date())[5:] for d in k.index]))
    b, hc, H, V, log = slots(S, o["r"], o["cost"]); print("  held at the end", sorted(c[H[-1]])); print("  last entries", [(str(ix[t].date()), c[a], c[j]) for t, _, a, j in log[-8:]])
    s = S.iloc[-1].dropna().sort_values(ascending=False); print("  top 12 now", list(s.index[:12]))
print("average cost of the claimed ten a side", {k: round(100 * float(o["cost"][k].iloc[-1]), 2) for k in claim}); print("discount, last six days"); print((100 * o["disc"][claim].iloc[-6:]).round(1).T.to_string(header=False)); print("funds eligible, last six days", o["elig"].iloc[-6:].sum(axis=1).tolist())
