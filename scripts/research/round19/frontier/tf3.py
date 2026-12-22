"""Is the one-day reversal real or bid-ask bounce? Signal measured up to k hours before the fill, at every entry hour. Gross and net a year, %."""
from tf import *
P = hourly()
def run(hour, skip, n=1, H=1, minv=5e6, end="2026-12-20"):
    d = daily(P, hour); med = d["qv"].rolling(14, min_periods=5).median().shift(1); vol = d["ret"].rolling(20, min_periods=8).std().shift(1); u = (med > minv) & (d["o"].notna().cumsum() > 10)
    q = P["o"].shift(skip); x = q[q.index.hour == hour]; x.index = x.index.normalize(); s = -np.log(x).diff(n)
    r, c = book(legs(s.reindex(d["o"].index).where(u), vol).rolling(H, min_periods=1).mean(), d); return r["2026-04-20":end], c["2026-04-20":end]
for skip in (0, 1, 2, 4):
    a = [run(h, skip) for h in range(0, 24, 2)]
    print("skip", skip, "gross by entry hour 0,2..22:", " ".join(f"{(r + c).mean() * 36500:4.0f}" for r, c in a), "| avg gross", round(np.mean([(r + c).mean() for r, c in a]) * 36500), "net", round(np.mean([r.mean() for r, c in a]) * 36500), "all-hours book", stat(sum(r for r, _ in a) / 12))
