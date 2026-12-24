"""Final waiting line (cand) and index weights of members (wts). Hand fixes follow the published rule, not the outcome: exchange dates, listed share classes only (rule until May 2026), depositary shares out, targets of a signed takeover out, broken share counts out."""
from line2 import *
OUT = (ADS - {"ARM"}) | (LP - {"CCEP"}) | set("TLRY LOGC MQ ASRT INDP SLXN VRNA HTHT ONC MLCO IQ KSPI".split()) | set("CTRA JNPR KVUE LUMN BMBL".split())      # broken counts; New York listings
SINCE = {k: v for k, v in (x.split(":") for x in "TER:2018-11-27 NWL:2018-12-10 XRX:2019-08-12 APA:2020-01-02 CPB:2024-08-13 MTCH:2020-07-06 STX:2009-12-01 DPZ:2024-12-24 WTW:2016-01-05 TXG:2019-09-20".split())}
DEAL = {"NXPI": ("2016-10-27", "2018-07-26"), "HOLX": ("2025-10-21", "2099"), "EXAS": ("2025-11-20", "2099"), "SGEN": ("2023-03-13", "2099"), "SPLK": ("2023-09-21", "2099"), "HZNP": ("2022-12-12", "2099"), "ALTR": ("2024-10-30", "2099"), "XRAY": ("2015-09-15", "2016-02-29")}
LISTED = {"TEAM": .47, "ZM": .6, "DDOG": .75, "ABNB": .5, "WDAY": .7, "APP": .8, "CRWV": .72, "Z": .8, "LYFT": .97, "ROKU": .88, "TTD": .9, "OKTA": .94, "CRWD": .85, "AZN": .2}      # share of the company that is listed, to May 2026
XOK = [k for k, y in enumerate(XS) if y not in ADS]; MEMX = {t for t in ("ASML", "SHOP", "TRI", "FER", "CCEP", "VOD", "LBTYK", "FOXA", "NWSA")}
def cand(s, k=10):
    """[(symbol, value in bn, panel column or -1)] first k in line at close s"""
    d = str(days[s])[:10]; i, m = line(s, 60); L = []; done = set()
    for j, x in zip(i, m):
        y = YS[j] or last[j]
        if y in OUT or y in done or d < SINCE.get(y, "0") or (y in DEAL and DEAL[y][0] <= d < DEAL[y][1]) or y == "SIRI" or y == "LCID" and d > "2025-08-28" or y == "AZN" and not "2021-07-21" <= d < "2026-01-20" or (y == "AVGO" and d < "2017"): continue
        done.add(y); L.append((y, float(x) / 1e9 * (LISTED.get(y, 1) if d < "2026-05-01" else 1), int(j)))
    q = ps(s); names = {t for t, n in zip(tick(s), range(K)) if t}
    for n in XOK:
        y = XS[n]; x = float(XM[q, n]); v = float(XV[q, n])
        if y in OUT or y in done or y in names or not (x > 5e9 and v > 4e7 and v * 252 / x > .25) or d < MOVE.get(y, "0") or y in ("SHOP",) and d < "2025-03-31" or y == "ASML" and d < "2017-11-01" or y == "LBTYK" and "LBTYA" in names: continue
        L.append((y, x / 1e9, -1))
    return sorted(L, key=lambda r: -r[1])[:k]
def tick(s): return [k.split("|")[0] if (M[s, n] or M[min(s + 1, T - 1), n]) else "" for n, k in enumerate(nm)] if False else [str(k) if M[s, n] else "" for n, k in enumerate(key)]
if __name__ == "__main__":
    print("keys", list(key[:6]), list(nm[:6]))
    v = events(); v = v[(v.side == "add") & (v.eff >= "2014-12-01") & ~v.spin]; hit = []
    for (e_, a, k), h in v.groupby(["eff", "ann", "kind"]):
        L = cand(int(h.a.iloc[0]) - 1, 40); w = [x[0] for x in L]; r = [w.index(t) + 1 if t in w else 99 for t in h.t]; hit += [(a, k, t, x) for t, x in zip(h.t, r)]; print(a[2:], k[0], " ".join(f"{t}#{x}" for t, x in zip(h.t, r)), "|", " ".join(f"{y}{x:.0f}" for y, x, _ in L[:5 if k == "swap" else 8]))
    hit = pd.DataFrame(hit, columns=["ann", "kind", "t", "rank"]); hit.to_parquet(D / "hit.parquet"); x = hit[hit.kind == "swap"]; print("swap: first", (x["rank"] == 1).mean().round(2), "top 3", (x["rank"] <= 3).mean().round(2), "of", len(x))
