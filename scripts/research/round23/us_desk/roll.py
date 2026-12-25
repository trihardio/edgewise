"""Rolling proof of the design itself: each January take the account form with the best Sharpe over bills on the years before (from 2014), trade it the next year. Forms: a8 (uncapped). And the mean of all forms."""
from acct import *
z = np.load(H / "data/a8.npz"); K = [k for k in z.files if not k.endswith("_2x")]; sx = lambda x: (x - 0).mean() / x.std()
for f, s in (("", "1x costs"), ("_2x", "2x costs")):
    q = [k for k in K if k + f in z.files]; o = TB.copy(); ch = {}
    for Y in range(2016, 2027): p = (yr >= 2014) & (yr < Y); c = max(q, key=lambda k: sx((z[k + f] - TB)[p])); ch[Y] = c; o[yr == Y] = z[c + f][yr == Y]
    show(f"rolling choice among {len(q)} forms, {s}", o); print("     ", ch); show("mean of all forms", np.mean([z[k + f] for k in q], 0))
