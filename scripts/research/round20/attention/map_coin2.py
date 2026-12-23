"""map_coin.py without the waits: CoinPaprika's free quota ended at ~370 coins, the rest take website and GitHub owner from DefiLlama's protocol list (same ticker, biggest TVL)."""
import sys; sys.dont_write_bytecode = True
import json, re, urllib.parse
from pathlib import Path
import pandas as pd
ME = Path(__file__).parent; R17 = ME.parents[1] / "round17/data"; C = ME / "data/paprika"; ld = lambda f: json.loads((C / f).read_text())
allc = pd.DataFrame(ld("_coins.json")); cap = {t["id"]: t["quotes"]["USD"]["market_cap"] or 0 for t in ld("_tickers.json")}
import pyarrow.parquet as pq
cols = [k for k in pq.read_schema(R17 / "close.parquet").names if k.startswith("binance:")]
b0 = lambda k: re.sub(r"^(1000000|10000|1000|1M)", "", re.sub(r"(USDT|USDC|BUSD)$", "", k.split(":")[1])); dom = lambda u: urllib.parse.urlparse(u).netloc.lower().removeprefix("www.")
allc["cap"] = allc.id.map(cap).fillna(0); allc["rank0"] = allc["rank"].replace(0, 10**9); by = {s: g.sort_values(["cap", "rank0"], ascending=[False, True]) for s, g in allc.groupby(allc.symbol.str.upper())}
L = {}
for p in sorted(json.loads((ME / "data/llama.json").read_text()), key=lambda p: p.get("tvl") or 0):
    if (p.get("symbol") or "-") != "-": L[p["symbol"].upper()] = p
rows = []
for k in cols:
    b = b0(k); g = by.get(b.upper()); web = gh = []; nm = src = None
    if g is not None and (C / f"{g.id.iloc[0]}.json").exists():
        d = ld(f"{g.id.iloc[0]}.json"); l = d.get("links") or {}; nm, src = d.get("name"), "paprika"; web = [dom(u) for u in l.get("website", [])]; gh = [m.group(1).lower() for u in l.get("source_code", []) if (m := re.search(r"github\.com/([^/?#]+)", u))]
    p = L.get(b.upper())
    if p and (not web or not gh):
        nm, src = nm or p["name"], (src or "") + "+llama"; web = web or [dom(p.get("url") or "")]; h = p.get("github") or []; gh = gh or [x.lower().split("/")[0] for x in (h if isinstance(h, list) else [h]) if x]
    rows.append((k, b, nm, "|".join(dict.fromkeys(w for w in web if w)), "|".join(dict.fromkeys(gh)), src))
m = pd.DataFrame(rows, columns="sym base name web gh src".split()); m.to_csv(ME / "data/map_coin.csv", index=False)
print(len(m), "web", (m.web != "").sum(), "gh", (m.gh != "").sum(), m.src.value_counts().to_dict()); print(m[m.web == ""].base.tolist()[:120])
