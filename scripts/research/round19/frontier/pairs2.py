"""Every pair of liquid perps on the same thing or nearly: which gaps close after costs? Four settings each, then the average."""
from pairs import *
from itertools import combinations
v = P["qv"].tail(720).sum() / 30e6; n = C.notna().sum(); G = {"korea": ["EWYUSDT", "KODEX200USDT", "SAMSUNGUSDT", "SKHYNIXUSDT", "SKHYUSDT", "KORUUSDT", "HYUNDAIUSDT"], "gold": ["XAUUSDT", "XAGUSDT", "GLDUSDT", "SLVUSDT", "XPTUSDT", "XPDUSDT", "PAXGUSDT"],
 "index": ["SPYUSDT", "QQQUSDT", "SOXLUSDT", "SMHUSDT", "SOXXUSDT", "TQQQUSDT", "IWMUSDT", "DRAMUSDT"], "tw": ["TSMUSDT", "TSMCUSDT", "EWTUSDT"], "hk": ["TENCENTUSDT", "HK0700USDT", "BABAUSDT", "KWEBUSDT", "KSTRUSDT"]}
print({k: (round(v[k], 1), int(n[k] / 24)) for g in G.values() for k in g if k in C})
for g, ks in G.items():
    for a, b in combinations([k for k in ks if k in C and n[k] > 24 * 60 and v[k] > 1], 2):
        rs = []
        for W in (120, 240):
            for z in (1.5, 2.5): s, p, r = pair(a, b, W, z); rs.append(r.resample("D").sum())
        d = sum(rs) / 4; h = len(d) // 2; print(f"{g:6s}{a[:-4]:>9s}/{b[:-4]:9s} {stat(d)} halves {d[:h].mean() * 36500:5.0f} {d[h:].mean() * 36500:5.0f} | each", " ".join(f"{x.sum() * 100:5.1f}" for x in rs))
