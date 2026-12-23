"""DefiLlama free endpoints, daily: stablecoins (total, big issuers, by chain), and TVL, DEX volume and fees by chain. -> data/ll_*.parquet"""
import json, time, urllib.request, urllib.parse, pathlib, pandas as pd
D = pathlib.Path(__file__).parent / "data"; F = pathlib.Path(__file__).parents[2] / "round19/frontier/data"
day = lambda t: pd.Timestamp(int(t), unit="s").normalize()  # noqa: E731


import re
from web import js  # noqa: E402
get = lambda u: js(u, D / "ll" / (re.sub(r"[^A-Za-z0-9]+", "_", u[8:])[-120:] + ".gz"), small=True)  # noqa: E731


peg = lambda r: sum(v for v in (r or {}).values() if v)  # noqa: E731
S = {}
x = get("https://stablecoins.llama.fi/stablecoincharts/all")
S["all"] = pd.Series({day(r["date"]): (r["totalCirculatingUSD"] or {}).get("peggedUSD", 0) for r in x})
for i, n in ((1, "USDT"), (2, "USDC"), (3, "UST"), (4, "BUSD"), (5, "DAI"), (7, "TUSD"), (146, "USDe"), (119, "FDUSD")):
    x = get(f"https://stablecoins.llama.fi/stablecoincharts/all?stablecoin={i}"); time.sleep(.5)
    if x: S[n] = pd.Series({day(r["date"]): peg(r.get("totalCirculatingUSD")) for r in x})
pd.DataFrame(S).to_parquet(D / "ll_stable_total.parquet")

# Stablecoins and TVL by chain up to 30 November 2026 are already in round19/frontier/data (ll_stable, ll_tvl). Missing there: DEX volume by chain, and stablecoins on chains without an own coin (Base) or shared ones (Ethereum).
C = "Ethereum Solana BSC Base Arbitrum Avalanche Polygon Tron Sui Aptos Optimism Near Sei Injective Starknet Mantle Linea Scroll Ton Cardano Berachain Sonic Fantom Hyperliquid%20L1 Celo Cronos Osmosis Terra%20Classic Movement Unichain zkSync%20Era Hedera Stacks Algorand Flare Polkadot Monad Plasma".split(); O = {}
for q in C:
    x = get(f"https://api.llama.fi/overview/dexs/{q}?excludeTotalDataChart=false&excludeTotalDataChartBreakdown=true")
    if x and x.get("totalDataChart"): O[q.replace("%20", " ")] = pd.Series({day(t): float(v or 0) for t, v in x["totalDataChart"]})
    print(q, len(O.get(q.replace("%20", " "), [])), flush=True)
f = pd.DataFrame({k: v.groupby(level=0).last() for k, v in O.items()}).sort_index(); f.to_parquet(D / "ll_dex_chain.parquet"); T = {}
for q in ("Ethereum", "Base", "Solana", "BSC", "Tron", "Hyperliquid%20L1"):
    if x := get("https://stablecoins.llama.fi/stablecoincharts/" + q): T[q.replace("%20", " ")] = pd.Series({day(r["date"]): (r.get("totalCirculatingUSD") or {}).get("peggedUSD", 0) for r in x})
pd.DataFrame(T).to_parquet(D / "ll_stable_chain.parquet"); print("done", f.shape, len(T))
