"""Coins held by each exchange, daily, from DefiLlama's proof-of-reserve wallets -> data/cex/<slug>.parquet (day, sym, qty, usd). Raw answers are not kept (30-100 MB each)."""
import json, sys, pathlib, pandas as pd
from web import js
D = pathlib.Path(__file__).parent / "data"; P = json.load(open(pathlib.Path(__file__).parents[2] / "round19/frontier/data/llama_protocols.json"))
C = sorted((p for p in P if p.get("category") == "CEX"), key=lambda p: -(p.get("tvl") or 0)); print(len(C), [(p["slug"], round((p.get("tvl") or 0) / 1e9, 2)) for p in C[:40]], flush=True)
W = sys.argv[1:]                                                                                 # slugs, in the order wanted
for p in sorted((p for p in C if p["slug"] in W), key=lambda p: W.index(p["slug"])):
    s = p["slug"]; f = D / f"cex/{s}.parquet"
    if f.exists(): continue
    raw = D / f"cex/{s}.json"
    try: x = json.load(open(raw)) if raw.exists() else js(f"https://api.llama.fi/protocol/{s}")
    except Exception as e: print("lost", s, repr(e)[:120], flush=True); continue  # noqa: BLE001
    if not x: print("none", s); continue
    U = {r["date"]: r["tokens"] for r in x.get("tokensInUsd") or []}; o = []
    for r in x.get("tokens") or []:
        u = U.get(r["date"], {}); o += [(r["date"], k, v, u.get(k)) for k, v in r["tokens"].items()]
    if not o: print("empty", s); continue
    d = pd.DataFrame(o, columns=["t", "sym", "qty", "usd"]); d["day"] = pd.to_datetime(d.pop("t"), unit="s"); d["qty"] = pd.to_numeric(d.qty, errors="coerce").astype("float32"); d["usd"] = pd.to_numeric(d.usd, errors="coerce").astype("float32")
    d["sym"] = d.sym.astype("category"); t = f.with_suffix(".tmp"); d.to_parquet(t); t.replace(f); print(s, len(d), d.day.min().date(), d.day.max().date(), d.sym.nunique(), flush=True); del x, U, o, d
