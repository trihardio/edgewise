"""The waiting line, second version: adds companies the panel lacks (ext.npz), drops American depositary shares (their count is not in any free table; PDD, JD to 2020 and AZN kept), partnerships, doubles and broken counts, and lists the first 15 at each month-end."""
from line import *
from line import line as _l
e = np.load(D / "ext.npz"); XS = e["sym"].astype(str); XM = e["MC"]; XV = e["DV20"]
NM = {l.split("|")[0]: l.split("|")[1] for f in ("nasdaqlisted.txt",) for l in open(D / f, encoding="utf-8") if "|" in l}
ADS = {t for t, n in NM.items() if "Depositary" in n or " ADS" in n} | {"HTHT", "MLCO", "VRNA", "ONC", "BGNE", "SGEN"} - {"SGEN"}; ADS -= {"PDD", "AZN"}
LP = {t for t, n in NM.items() if " L.P" in n or "Partner" in n or "Limited Partnership" in n or " LP" in n} | {"PAA", "IEP", "CG"}
if __name__ == "__main__":
    print("ADS", len(ADS), "LP", sorted(LP)[:30]); seen = {}
    me = [t for t in range(ix("2015-01-01"), T - 1) if days[t].astype("datetime64[M]") != days[t + 1].astype("datetime64[M]")]
    for s in me:
        i, m = line(s, 40); r = 0
        for j, x in zip(i, m):
            y = YS[j] or last[j]
            if y in ADS or y in LP: continue
            r += 1
            if r > 12: break
            seen.setdefault((y, int(j)), []).append((str(days[s])[:7], r, round(x / 1e9)))
    for (y, j), g in sorted(seen.items(), key=lambda x: x[1][0]): b = min(g, key=lambda x: x[1]); print(f"{y}:{g[0][0]}~{g[-1][0]} n{len(g)} best#{b[1]} {b[2]}bn", end=" | ")
