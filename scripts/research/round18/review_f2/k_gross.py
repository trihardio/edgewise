"""F2 minus the year-high book with costs off: how much of the gap is only lower turnover."""
from lib import *
m = prep(panel()); T = clean(m, tables()); pr = profits(m, T); S = score(m, *pr); H = score(m, *pr, use=("hi",)).where(S.notna()); o = {}
for w, (a, b) in dict(design=W1, sealed=W2).items():
    x = {n: {k: book(m, s, a, b, k=k)[0].pct_change().dropna().mean() * 24500 for k in (0., 1.)} for n, s in (("F2", S), ("HI", H))}; o[w] = {f"gap_{int(k)}x": round(x["F2"][k] - x["HI"][k], 1) for k in (0., 1.)}
save("gross", o); print(json.dumps(o, default=float))
