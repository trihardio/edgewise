"""The cascades: worst market bar of every day, clusters of 5 days merged, top ones by the median coin's 15-minute low; UTC day of the worst bar."""
from cg import *
x = pd.read_parquet(D / "s2.parquet"); s = x.sync_low.copy(); out = []
def take(s, n):
    s = s.copy()
    for _ in range(n): d = s.idxmin(); out.append(d); s[abs((s.index - d).days) <= 5] = 0
take(s, 22); a = set(out)
for y in ("2022", "2023", "2024", "2025", "2026"): z = s[y].copy(); [z.__setitem__(abs((z.index - d).days) <= 5, 0) for d in a]; take(z, 3 if y != "2026" else 6)
rows = []
for d in sorted(set(out)):
    t = DAYS.get_loc(d); q, lo, hi = window(t); b = int(np.nanmedian(np.where(np.isfinite(q[0]), lo, np.nan), 1).argmin()); w = d + pd.Timedelta(hours=4, minutes=15 * b); rows.append(dict(window=d.date(), bar=w, utc_day=w.date(), sync_low=round(100 * x.sync_low[d]), btc=round(100 * x.btc_low[d]), coins=int(x.coins[d]), A=round(100 * x.both_A[d], 1), B=round(100 * x.both_B[d], 1), C=round(100 * x.both_C[d], 1)))
c = pd.DataFrame(rows); c.to_csv(H / "cascades.csv", index=False); print(c.to_string())
