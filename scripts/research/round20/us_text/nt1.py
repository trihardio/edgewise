"""Short the late filers: first look at the book by size floor and holding time."""
from book import *
e = pd.read_parquet(W / "e_nt.parquet"); e = e[(e.p >= 3) & ~(e.dv20 < 1e6) & (e.k >= np.searchsorted(days, np.datetime64("2011-07-01")))]
print("events", len(e), "dead-named", int((SRC[e.j] == 0).sum()))
for f in (1e8, 3e8, 1e9):
    q = e[e.mc >= f]; print("cap floor", f / 1e6, len(q), {h: (round(100 * tstat(q[f'x{h}'], q.k)[0], 2), round(tstat(q[f'x{h}'], q.k)[1], 1)) for h in (1, 5, 21, 42, 63, 126)})
    for H in (21, 63, 126):
        o = run(wants(q.j.values, q.k.values, H)); print(stats(o["ret"], o["t"], f"  short H{H} n{o['n'].mean():.0f} g{o['gross'].mean():.2f} b{o['borrow'].sum() * 252 / len(o['ret']) * 100:.1f}%")[0], flush=True)
