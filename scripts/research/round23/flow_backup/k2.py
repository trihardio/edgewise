"""Does a losing last year say anything about the next quarter? Asked of books, not of the Flow Book alone: 68 single facts of round 19, 42 of this lab, and round 22's crypto books. Trailing return in swings, next 90 days in swings, every 30 days; average over all start days would change nothing here, the steps are pooled."""
from c import *
R = pd.read_parquet(RS / "round22/portfolio/data/R.parquet"); z = pd.read_parquet(RS / "round19/flowbook/data/zoo.parquet"); z.index = pd.DatetimeIndex(z.index).tz_localize(None); n = pd.read_parquet(D / "n1_facts.parquet").astype(float)
cr = [c for c in ("flowc", "lean_hist", "leanokx2", "gate", "crowdf", "picker", "miner", "mlbook", "rotcore", "listing2", "unlock", "bounce", "teamexit", "venue_new", "crash_new", "pickbook", "carry", "shared", "calmbull") if c in R]
for nm, X in (("68 facts, their good side", z * np.sign(z["2020-09":"2021"].mean())), ("84 fact books, both sides", n), (f"{len(cr)} coin books", R[cr])):
    X = X["2021":] if "books" not in nm or "fact" in nm else X
    for L in (180, 365):
        a, b = [], []
        for t in range(L, len(X) - 90, 30):
            h, f = X.iloc[t - L:t], X.iloc[t:t + 90]; ok = h.notna().mean().gt(.95) & f.notna().all() & h.std().gt(0); s = h.std() * 365 ** .5; a.append((h.sum() / s / (L / 365) ** .5)[ok]); b.append((f.sum() / s * 4)[ok])
        A, B = pd.concat(a), pd.concat(b); c = [x.corr(y, method="spearman") for x, y in zip(a, b) if len(x) > 8]; print(f"{nm:28s} last {L} days: below 0 next Sharpe {B[A < 0].mean():+.2f} ({(A < 0).sum()}), 0 to 1 {B[(A >= 0) & (A < 1)].mean():+.2f} ({((A >= 0) & (A < 1)).sum()}), above 1 {B[A >= 1].mean():+.2f} ({(A >= 1).sum()}) | rank correlation across books {np.mean(c):+.2f}, t on separate quarters {np.mean(c) / np.std(c) * (len(c) / 3) ** .5:.1f}")
