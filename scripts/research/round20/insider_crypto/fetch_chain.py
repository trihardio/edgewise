"""Insider wallets of ERC-20 coins: the first big receivers of each token, and everything they did with it since.

Keyless Etherscan-style explorer (routescan). For each coin with a Binance perp and an Ethereum contract, in seeded random order:
  1. its first 1,000 transfers -> supply minted, and the 10 wallets that received most of it (at least 0.3% of supply), 6 since coin 4;
  2. each wallet's own transfers of that token, oldest first, up to 1,000 (a wallet busier than that is an exchange or a contract).
"Insider" uses no name labels, so nothing is known with hindsight. Output data/chain/<COIN>.json.gz. Resumes per coin.
"""
import gzip, json, random, sys, time, urllib.request
from pathlib import Path

import pyarrow.parquet as pq

H = Path(__file__).resolve().parent
OUT = H / "data" / "chain"
OUT.mkdir(parents=True, exist_ok=True)
B = "https://api.routescan.io/v2/network/mainnet/evm/1/etherscan/api?module=account&action=tokentx&sort=asc"
ZERO = "0x" + "0" * 40


def call(q, tries=6):
    for n in range(tries):
        try:
            r = urllib.request.urlopen(urllib.request.Request(B + q, headers={"User-Agent": "paper-research-reader", "Accept-Encoding": "gzip"}), timeout=90)
            b = r.read()
            d = json.loads(gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b)
            if isinstance(d.get("result"), list):
                return d["result"]
            if "No transactions" in str(d):
                return []
            err = str(d)[:200]
        except OSError as e:
            err = e
        time.sleep(3 * 2**n)
    print("skip", q, err, flush=True)
    return None


def slim(rows):
    return [[int(r["timeStamp"]), r["from"], r["to"], int(r["value"])] for r in rows]


def coins():
    names = pq.ParquetFile(H.parents[1] / "round19/trend/data/p4_open.parquet").schema_arrow.names
    perps = {c[8:-4] for c in names if c.startswith("binance:") and c.endswith("USDT")}
    base = {}
    for p in perps:
        base.setdefault(p[7:] if p.startswith("1000000") else p[4:] if p.startswith("1000") else p, p)
    addr = {}
    for c in json.loads((H / "data/binance_networks.json").read_text())["data"]:
        for n in c.get("networkList") or []:
            if n.get("network") == "ETH" and str(n.get("contractAddress") or "").startswith("0x"):
                addr[c["coin"]] = n["contractAddress"].lower()
    dup = {}
    for t in json.loads((H / "data/coingecko_tokens.json").read_text())["tokens"]:
        dup.setdefault(t["symbol"].upper(), []).append(t["address"].lower())
    out = {b: (p, addr.get(b) or (dup[b][0] if len(dup.get(b, [])) == 1 else None)) for b, p in base.items()}
    out = sorted((b, p, a) for b, (p, a) in out.items() if a)
    random.Random(20).shuffle(out)
    return out


if __name__ == "__main__":
    L = coins()
    print(len(L), "coins", flush=True)
    for k, (b, p, a) in enumerate(L):
        f = OUT / f"{b}.json.gz"
        if f.exists():
            continue
        t0 = time.time()
        first = call(f"&contractaddress={a}&page=1&offset=1000")
        if not first:
            continue
        dec = int(first[0]["tokenDecimal"] or 18)
        g = slim(first)
        minted = sum(v for t, s, d, v in g if s == ZERO)
        got = {}
        for t, s, d, v in g:
            if d != ZERO:
                got[d] = got.get(d, 0) + v
        top = [w for w, v in sorted(got.items(), key=lambda x: -x[1]) if minted and v >= .003 * minted][:6]
        W = {}
        for w in top:
            r = call(f"&contractaddress={a}&address={w}&page=1&offset=1000")
            W[w] = slim(r or [])
            time.sleep(0.3)
        tmp = f.with_suffix(".part")
        tmp.write_bytes(gzip.compress(json.dumps({"coin": b, "perp": p, "address": a, "decimals": dec, "minted": minted, "first": g, "wallets": W}).encode()))
        tmp.rename(f)
        print(k, b, len(g), len(top), sum(map(len, W.values())), round(time.time() - t0), "s", flush=True)
    print("done", flush=True)
