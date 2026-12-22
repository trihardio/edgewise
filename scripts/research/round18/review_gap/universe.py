"""Is the coin list complete? Archive folders against the panel. Writes out_universe.txt"""
import json, pandas as pd, bt
sp,um=(set((bt.H/f"cache/arch_{k}.txt").read_text().split()) for k in ("spot","um"))
s=pd.read_csv(bt.H/"cache/sealed_syms.csv"); d=pd.read_csv(bt.H/"cache/sealed_dropped.csv")
def spot(x):
    for p in ("","1000000","1000","1M","10000"):
        if x.startswith(p) and x[len(p):] in sp: return x[len(p):]
um={x for x in um if x.endswith("USDT") and "_" not in x}
u=pd.read_csv(bt.H.parents[1]/"round16/p2_data/universe.csv"); u=u[u.exchange=="binance"].set_index("symbol")
miss=[(x,spot(x)) for x in sorted(um-set(s.sym)) if spot(x)]
L=[f"USDT perps in archive {len(um)}, with a spot folder {sum(spot(x) is not None for x in um)}, in my panel {len(s)}"]
L.append("have a spot pair but not in the panel: "+str([(x,z,(d.set_index('sym').why.get(x) or ('not a coin' if x in u.index and u.not_a_coin[x] else 'not in universe.csv' if x not in u.index else '?'))) for x,z in miss]))
i=json.load(open(bt.H/"cache/perp_info.json")); live={x["symbol"] for x in i["symbols"] if x["status"]=="TRADING"}
j=json.load(open(bt.H/"cache/spot_info.json")); sl={x["symbol"] for x in j["symbols"] if x["status"]=="TRADING"}
L.append(f"panel coins now dead: perp {sum(x not in live for x in s.sym)}, spot {sum(x not in sl for x in s.spot)} of {len(s)}")
print("\n".join(L)[:3500]); (bt.H/"out_universe.txt").write_text("\n".join(L)+"\n")
