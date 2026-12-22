"""DefiLlama daily fees, revenue, DEX volume by token, and stablecoins and TVL by chain token, on the Binance perp panel's columns."""
import json, sys, time, urllib.request, urllib.parse, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; D = H / "data"; sys.path.insert(0, str(H.parent / "flowbook"))
from lib import Panel
P = Panel(); base = {k.split(":")[1][:-4]: k for k in P.cols}
for pre in ("1000", "1000000", "1M"):
    for b in list(base):
        if b.startswith(pre): base.setdefault(b[len(pre):], base[b])
prot = json.load(open(D / "llama_protocols.json")); byid = {str(p["id"]): p for p in prot}
par = {}
for p in prot:
    if p.get("symbol") not in (None, "-", ""): par.setdefault(p.get("parentProtocol") or p["name"], p["symbol"].upper())
chains = json.load(open(D / "ll_chains.json")); csym = {c["name"]: c["tokenSymbol"].upper() for c in chains if c.get("tokenSymbol")}
ALIAS = {"MATIC": "POL"}
def sym(p):
    if p.get("protocolType") == "chain": s = csym.get(p["name"]) or csym.get(p["displayName"])
    else:
        q = byid.get(str(p["defillamaId"])) or {}
        s = q.get("symbol") if q.get("symbol") not in (None, "-", "") else par.get(p.get("parentProtocol") or p["name"])
    return s.upper() if s else None
def panel(f, name):
    d = json.load(open(D / f)); m = {}
    for p in d["protocols"]:
        s = sym(p)
        if s in base: m[p["displayName"]] = m[p["name"]] = base[s]
    rows = {}
    for t, x in d["totalDataChartBreakdown"]:
        r = {}
        for k, v in x.items():
            if k in m and v: r[m[k]] = r.get(m[k], 0) + float(v)
        rows[pd.Timestamp(t, unit="s", tz="UTC").normalize()] = r
    o = pd.DataFrame.from_dict(rows, orient="index").sort_index().reindex(P.idx); o.astype("float32").to_parquet(D / f"ll_{name}.parquet")
    print(name, o.shape, "coins by year", o.notna().resample("YE").max().sum(axis=1).to_dict().values(), flush=True)
panel("ll_dailyFees.json", "fees"); panel("ll_dailyRevenue.json", "rev"); panel("ll_dexs.json", "dex")
def g(u):
    for k in range(5):
        try:
            with urllib.request.urlopen(u, timeout=60) as r: return json.loads(r.read())
        except Exception as e: time.sleep(3 * (k + 1))
st = {c["name"] for c in json.load(open(D / "ll_stchains.json"))}
S, T = {}, {}
use = [(c, s) for c, s in csym.items() if s in base]
for c, s in use:
    if c in st and (x := g("https://stablecoins.llama.fi/stablecoincharts/" + urllib.parse.quote(c))):
        q = pd.Series({pd.Timestamp(int(r["date"]), unit="s", tz="UTC").normalize(): (r.get("totalCirculatingUSD") or {}).get("peggedUSD", 0) for r in x})
        S[base[s]] = S[base[s]].add(q, fill_value=0) if base[s] in S else q
    if x := g("https://api.llama.fi/v2/historicalChainTvl/" + urllib.parse.quote(c)):
        q = pd.Series({pd.Timestamp(r["date"], unit="s", tz="UTC").normalize(): r["tvl"] for r in x})
        T[base[s]] = T[base[s]].add(q, fill_value=0) if base[s] in T else q
for n, x in (("stable", S), ("tvl", T)):
    o = pd.DataFrame(x).reindex(P.idx).astype("float32"); o.to_parquet(D / f"ll_{n}.parquet"); print(n, o.shape, list(o.notna().resample("YE").max().sum(axis=1)))
