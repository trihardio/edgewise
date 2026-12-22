"""Live, survivor-free sample of new DEX coins: note each coin when it first shows, then read price and liquidity at fixed times after that.
Two lists: brand-new pools (GeckoTerminal) and coins whose team just paid for a DexScreener profile or boost."""
import json, sys, time, urllib.request, pathlib
D = pathlib.Path(__file__).parent / "data"; HOURS, FOLLOW = float(sys.argv[1]), float(sys.argv[2]); AGES = [0, 5, 10, 20, 30, 45, 60, 90, 120, 180]
seen, due, t0 = set(), [], time.time(); f = open(D / "dex_live.jsonl", "a"); nxt = {"g": 0, "p": 0}; n = 0
def get(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"}), timeout=30) as r: return json.loads(r.read())
    except Exception as e: print(int(time.time() - t0), u[8:40], str(e)[:50], flush=True); return None
def add(net, tok, src):
    tok = tok.lower() if tok[:2] == "0x" else tok
    if (net, tok) in seen or net not in ("solana", "base", "bsc", "ethereum"): return
    seen.add((net, tok)); now = time.time(); due.extend((now + m * 60, net, tok, m, src, int(now)) for m in AGES)
while time.time() - t0 < (HOURS + FOLLOW) * 3600:
    now = time.time(); live = now - t0 < HOURS * 3600; n += 1
    if live and now > nxt["g"]:
        net = ["solana", "base", "solana", "bsc"][n % 4]; d = get(f"https://api.geckoterminal.com/api/v2/networks/{net}/new_pools?page=1"); nxt["g"] = now + (15 if d else 60)
        for p in (d or {}).get("data", []): add(net, p["relationships"]["base_token"]["data"]["id"].split("_", 1)[1], "new")
    if live and now > nxt["p"]:
        nxt["p"] = now + 30
        for u in ("token-profiles/latest/v1", "token-boosts/latest/v1"):
            for p in get("https://api.dexscreener.com/" + u) or []: add(p["chainId"], p["tokenAddress"], u.split("/")[0][6:])
    for net in ("solana", "base", "bsc", "ethereum"):
        r = sorted(d for d in due if d[1] == net and d[0] <= now)[:30]
        if len({d[2] for d in r}) >= 25 or (r and now - r[0][0] > 40):
            due = [d for d in due if d not in r]; q = get(f"https://api.dexscreener.com/tokens/v1/{net}/{','.join({d[2] for d in r})}"); best = {}
            if q is None: due += r; time.sleep(5); continue
            for x in q:
                a = x["baseToken"]["address"]; a = a.lower() if a[:2] == "0x" else a; l = (x.get("liquidity") or {}).get("usd") or 0
                if a not in best or l > best[a][0]: best[a] = (l, x)
            for d in r:
                l, x = best.get(d[2], (None, {})); f.write(json.dumps({"t": int(time.time()), "net": net, "a": d[2], "m": d[3], "src": d[4], "t0": d[5], "liq": l, "px": x.get("priceUsd"), "pair": x.get("pairAddress"),
                    "sym": (x.get("baseToken") or {}).get("symbol"), "v1": (x.get("volume") or {}).get("h1"), "v5": (x.get("volume") or {}).get("m5"), "tx5": (x.get("txns") or {}).get("m5"), "tx1": (x.get("txns") or {}).get("h1"),
                    "pc": x.get("priceChange"), "fdv": x.get("fdv"), "made": x.get("pairCreatedAt"), "dex": x.get("dexId")}) + "\n")
    f.flush(); time.sleep(1)
    if n % 120 == 0: print(int(time.time() - t0), len(seen), len(due), flush=True)
print("done", len(seen), flush=True)
