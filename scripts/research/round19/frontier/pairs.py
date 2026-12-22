"""Same company, two perps: how far do the prices drift apart and do they come back? Enter when the gap is z away from its trailing mean, leave at the mean. Fills one hour after the signal."""
from tf import *
P = hourly({x["underlyingType"] for x in META.values()}); C, F = P["o"], P["fund"].fillna(0)
def pair(a, b, W=24 * 10, z=2.0, zx=0.0, cost=28e-4, lag=1):
    s = np.log(C[a] / C[b]).dropna(); m, sd = s.rolling(W, min_periods=72).mean(), s.rolling(W, min_periods=72).std(); q = ((s - m) / sd).shift(lag); pos = np.zeros(len(s)); p = 0
    for i, x in enumerate(q.to_numpy()):
        if np.isnan(x): continue
        if p == 0: p = -1 if x > z else 1 if x < -z else 0
        elif p * x >= -zx: p = 0
        pos[i] = p
    pos = pd.Series(pos, s.index); r = pos * (s.shift(-1) - s).fillna(0) - pos.shift(1).fillna(0) * (F[a] - F[b]).reindex(s.index) - pos.diff().abs().fillna(0) * cost / 2
    return s, pos, r / 2          # half the money in each leg
if __name__ == "__main__":
    for a, b in (("SKHYNIXUSDT", "SKHYUSDT"), ("TSMCUSDT", "TSMUSDT"), ("HK0700USDT", "TENCENTUSDT"), ("EWYUSDT", "KODEX200USDT"), ("SAMSUNGUSDT", "SKHYNIXUSDT"), ("BZUSDT", "CLUSDT"), ("GOOGLUSDT", "GOOGUSDT"), ("SOXLUSDT", "SOXSUSDT"), ("XAUUSDT", "GLDUSDT"), ("BABAUSDT", "HK9988USDT"), ("ASEUSDT", "ASXUSDT")):
        if a not in C or b not in C: print(a, b, "missing"); continue
        for z in (1.5, 2.5):
            s, pos, r = pair(a, b, z=z); d = r.resample("D").sum(); n = int((pos.diff().abs() > 0).sum() / 2)
            print(f"{a[:-4]}/{b[:-4]} z{z} days {len(s) // 24} hourly gap sd {s.diff().std() * 1e4:.0f} bps, gap range {np.ptp(s) * 100:.0f}%, trades {n}, {stat(d)} | gross {(r.sum() + n * 28e-4 / 2) * 100:.1f}% total")
