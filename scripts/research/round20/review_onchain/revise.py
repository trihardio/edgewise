"""Did the exchange-balance history change after the fact? Archived defillama.com/cex pages (web.archive.org) hold the per-chain daily
dollar history as it stood that day. Compare with today's history (the raw file, summed over tokens)."""
import glob, json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; L = H.parent / "onchain/data/cex"; S = Path("/private/tmp/claude-501/s/778506764758/scratchpad/cex")
ONE = {"Cardano": "ADA", "XRPL": "XRP", "Ripple": "XRP", "Litecoin": "LTC", "Doge": "DOGE", "Dogechain": "DOGE", "Polkadot": "DOT", "dYdX": "DYDX", "Stellar": "XLM", "Algorand": "ALGO", "Near": "NEAR", "CosmosHub": "ATOM", "Cosmos": "ATOM", "Hedera": "HBAR",
       "Sui": "SUI", "TON": "TON", "Filecoin": "FIL", "EthereumClassic": "ETC", "Tezos": "XTZ", "Injective": "INJ", "Bitcoin": "BTC"}
for f in sorted(S.glob("*.html")):
    e, t = f.stem.rsplit("_", 1); e = {"gate-io": "gate", "huobi": "htx"}.get(e, e); s = f.read_text(errors="ignore")
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', s, re.S)
    if not m: continue
    p = json.loads(m.group(1))["props"]["pageProps"]; p = p.get("protocolData") or p; c = p.get("chainTvls") or {}
    ser = {k: pd.Series({pd.Timestamp(r["date"], unit="s").normalize(): r["totalLiquidityUSD"] for r in v["tvl"]}) for k, v in c.items() if isinstance(v, dict) and v.get("tvl")}
    if not ser: print(f.stem, "no history in the page"); continue
    x = pd.read_parquet(L / f"{e}.parquet"); x = x.reset_index() if "day" not in x else x; x["sym"] = x["sym"].astype(str).str.upper(); x["day"] = pd.to_datetime(x["day"]).dt.normalize()
    now = x.groupby("day")["usd"].sum(); old = pd.DataFrame(ser).iloc[:-1].sum(axis=1)
    r = (now.reindex(old.index) / old - 1).loc["2023-01-15":]
    print(f"\n{e} copy of {t[:8]}: {len(old)} days, total today/then: median {r.median():+.3%}, share of days off by >2%: {(r.abs() > .02).mean():.1%}, >10%: {(r.abs() > .1).mean():.1%}; by half year", {str(k)[:7]: round(100 * v.median(), 1) for k, v in r.groupby(pd.PeriodIndex(r.index, freq="6M").start_time)})
    o = []
    for k, sym in ONE.items():
        if k in ser and sym in set(x["sym"]):
            a = ser[k].iloc[:-1]; b = x[x["sym"] == sym].groupby("day")["usd"].sum().reindex(a.index); j = (a > 3e5) & (a.index >= "2023-01-15"); q = (b / a - 1)[j]
            if len(q) > 30: o.append(f"{sym} {len(q)}d med {q.median():+.2%} >5%: {(q.abs() > .05).mean():.0%} missing now {q.isna().mean():.0%}")
    print("  ", "; ".join(o)[:900])
