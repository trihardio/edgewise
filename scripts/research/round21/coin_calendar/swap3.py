"""Look at the trades of the Reopen Fade one by one: titles, moves, kinds, ages."""
from swap2 import *
q = events(("swap", "up", "dep")); q["net"] = [np.nan if (g := trade(int(i), int(h), 168, -1)) is None else g.sum() for i, h in zip(q.i, q.h)]; q["day_"] = [f"{T0 + pd.Timedelta(hours=int(h)):%y-%m-%d}" for h in q.h]; q.to_parquet(D / "reopen_ev.parquet")
g = q.dropna(subset=["net"]); s = lambda z, t: print(f"{t:26s} n {len(z):3d} mean {100*z.net.mean():+.1f} median {100*z.net.median():+.1f} t {z.net.mean()/z.net.std()*len(z)**.5:+.1f}")
for k, z in g.groupby("kind"): s(z, k)
for k, z in g.groupby("src"): s(z, k)
for a, b in ((-1, 14), (14, 60), (60, 180), (180, 9999)): s(g[(g.age >= a) & (g.age < b)], f"perp age {a}-{b}")
for k, z in g.groupby(["src", "kind"]): s(z, str(k))
print("coins", g.i.nunique(), "most", g.cs.value_counts().head(8).to_dict()); s(g.drop_duplicates("i"), "first event of a coin")
for nm, z in (("BEST", g.nlargest(14, "net")), ("WORST", g.nsmallest(10, "net")), ("2025-26 sample", g[g.y >= 2025].sample(14, random_state=2)), ("2020 sample", g[g.y == 2020].sample(8, random_state=2))):
    print(nm); [print(f"  {r.day_} {r.src[:4]} {r.kind:4s} {r.cs:7s} age {r.age:5.0f} net {100*r.net:+6.1f}  {r.title[:95]}") for r in z.itertuples()]
