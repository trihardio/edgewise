"""When to take the Flow Book out of the account. Paths of 5 years from its own daily returns (21-day blocks, own mean taken off): alive at the planned 16.7% a year, dying on a random day at a yearly rate, earning nothing afterwards.
A rule looks at the trailing return in units of the book's own swing. Money lost per year of holding a dead book: 7.5 points (18.0 - 10.5), of being without a live one: 2.6 (18.0 - 15.4), from p0.py at 2x crypto. After an exit the book runs on paper and comes back when its trailing return is above `back`."""
from c import *
x = pd.read_parquet(RS / "round22/portfolio/data/R.parquet")["flowc"].dropna().to_numpy(); vol = x.std() * 365 ** .5; x = x - x.mean(); rng = np.random.default_rng(5); N, T, B = 4000, 1825, 21
s = rng.integers(0, len(x), (N, T // B + 1)); z = x[(s[:, :, None] + np.arange(B)).reshape(N, -1)[:, :T] % len(x)]
def run(L, out, back, rate, mean=.167):
    die = rng.exponential(365 / rate, N) if rate > 0 else np.full(N, 1e9); alive = np.arange(T)[None] < die[:, None]; r = z + np.where(alive, mean, 0.) / 365; c = np.cumsum(np.column_stack([np.zeros(N), r]), 1); tr = np.full((N, T), np.nan); tr[:, L:] = (c[:, L:T] - c[:, :T - L]) / (vol * (L / 365) ** .5)       # known before day t
    on = np.ones((N, T), bool); st_ = np.ones(N, bool)
    for t in range(L, T): st_ = np.where(st_, tr[:, t] > out, tr[:, t] > back); on[:, t] = st_
    dead = ~alive; return on, alive, dead, die
rows = []; print(f"swing {vol:.3f}")
for rate in (0., .1, .25):
    print(f"\nyearly chance that the edge dies {rate:.0%}: points a year against always holding (5 years)")
    for L in (90, 180, 365):
        for out in (-1.5, -1., -.5, 0.):
            on, al, dd, die = run(L, out, .5, rate); g = (7.5 * (dd & ~on).mean() - 2.6 * (al & ~on).mean()); wrong = 100 * ((~on) & al).any(1).mean(); k = [np.argmax(~on[i, int(die[i]):]) for i in range(N) if die[i] < T - 400 and (~on[i, int(die[i]):]).any()]; rows.append(["drop rule", f"{rate}|{L}|{out}", round(g, 2), "", "", ""])
            print(f"  look back {L:3d} days, out below {out:+.1f} swings: {g:+.2f} | live book ever out within 5 years {wrong:.0f}% | days from death to exit, middle {np.median(k) if k else 0:.0f}")
h = pd.read_parquet(RS / "round22/portfolio/data/R.parquet")["flowc"].dropna(); print("\nreal book, worst trailing return in swings", {L: round(float((h.rolling(L).sum() / (vol * (L / 365) ** .5)).min()), 2) for L in (90, 180, 365)}); log(rows)
