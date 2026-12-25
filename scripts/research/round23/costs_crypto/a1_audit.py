"""What each live book trades and pays a year, today's form."""
from acc import *
R = []
for b in ALL:
    B = load(b); g = LIVE.get(b, 0.) if b != "lean_all" else B["side"] / .0015 * .001; r, t, c = acct(B, g); r2 = acct(B, g, k=2.)[0]; s, s2 = st(r), st(r2); r0 = acct(B, 0.)[0] if np.any(g) else r; m = B["side"] > .009
    gr = np.abs(B["W"][B["d"] >= B["start"]]).sum(1).mean(); R.append(dict(book=b, y=s["y"], sr=s["sr"], dd=s["dd"], y2x=s2["y"], sr2x=s2["sr"], turn=t.mean(), holds=2 * gr / t.mean(), cost=36500 * c.mean(), noband=st(r0)["y"], per_side_bp=1e4 * c.sum() / t.sum()))
print(pd.DataFrame(R).round(2).to_string(index=False))
