from panel import *
e = np.load(D / "ext.npz"); s = e["sym"].astype(str); M = e["MC"].astype("f8"); V = e["DV20"].astype("f8")
ok = (V * 252 / M > .25) & (V > 4e7); d = [ix(x) for x in ("2018-12-14","2020-12-11","2022-11-11","2023-12-08","2024-11-08","2025-05-09","2025-12-12","2026-05-08","2026-12-11")]
for t in d: i = np.argsort(-np.where(ok[t], M[t], 0))[:13]; print(str(days[t]), " ".join(f"{s[j]}{M[t,j]/1e9:.0f}/{V[t,j]/1e6:.0f}m" for j in i if ok[t, j]))
for t in ("SKHY","ARGX","SHOP","TRI","FER","CCEP","ASML"): j = list(s).index(t); f = np.flatnonzero(np.isfinite(M[:, j])); print(t, str(days[f[0]]), "jumps>40%", [str(days[q]) for q in f[1:] if abs(np.log(M[q,j]/M[q-1,j]))>.35][:6])
