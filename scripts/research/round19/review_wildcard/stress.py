"""Dead funds before 2010 are in no file. Stress: in 2007-10 to 2009-03 give the book extra collapses it cannot see, at the chain's own slot size."""
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): from final import *
s = pd.read_csv(H / "returns_discount_snapback_corrected.csv", index_col=0, parse_dates=True).ret
g = np.random.default_rng(0); win = np.where((s.index >= "2007-10-01") & (s.index <= "2009-03-31"))[0]
for n in (1, 2, 4):        # number of 5 to 10 slots that each lose 60%
    for K in (5, 10):
        z = []
        for _ in range(200):
            x = s.to_numpy().copy(); x[g.choice(win, n, replace=False)] -= .6 / K; z.append(stats(pd.Series(x, s.index)))
        z = pd.DataFrame(z).astype(float).median(); print(f"{n} slots of {K} lose 60%:", z.round(2).to_dict())
for h in (.02, .03, .04): print("flat haircut", h, {k: float(v) for k, v in stats((1 + s) * (1 - h) ** (1 / 252) - 1).items()})
for w in (2, 5): print("NAV unchanged on >60% of days, funds by", w, "yrs:", int(((d["nav"].diff() == 0).where(d["nav"].notna())[:str(2002 + w)].mean() > .6).sum()))
