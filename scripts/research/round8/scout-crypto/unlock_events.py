"""Build a DESIGN-WINDOW (< 2024-07-01) table of cliff unlock events from DefiLlama's free emissions dataset,
and say how many fall on coins that had a Binance USDT perp on that date. Schedule data only; no prices."""
import json, glob, collections, datetime as dt, os, bisect
S="/private/tmp/claude-501/s/262340811227/scratchpad/"
CUT=int(dt.datetime(2024,7,1,tzinfo=dt.timezone.utc).timestamp())
cg=json.load(open(S+"dl/cg_list.json")); sym={c["id"]:c["symbol"].upper() for c in cg}
vm=json.load(open(S+"vision_months.json"))   # symbol -> (first month, last month, n)
def perp_for(base):
    for s in (base+"USDT","1000"+base+"USDT","1000000"+base+"USDT"):
        if s in vm: return s
rows=[]; prot=0; mapped=0
for f in sorted(glob.glob(S+"dl/em/*.json")):
    j=json.load(open(f)); gid=j.get("gecko_id"); name=j["name"]
    labs=j["documentedData"]["data"]
    if not labs: continue
    prot+=1
    # cumulative unlocked by day (sum over labels), pre-cutoff only
    day=collections.defaultdict(float)
    for l in labs:
        for p in l["data"]:
            if p["timestamp"]<CUT: day[p["timestamp"]]+=p["unlocked"]
    ts=sorted(day)
    base=sym.get(gid); s=perp_for(base) if base else None
    mapped+= bool(s)
    for e in j["metadata"].get("unlockEvents",[]):
        if e["timestamp"]>=CUT: continue
        for c in e.get("cliffAllocations",[]):
            i=bisect.bisect_right(ts,e["timestamp"]-86400)-1   # cumulative BEFORE the event day
            prev=day[ts[i]] if i>=0 else 0.0
            rows.append(dict(proto=name,gecko=gid,sym=s,t=e["timestamp"],cat=c.get("category"),rec=c.get("recipient"),amt=c["amount"],prev_cum=prev,
                             pct_prev=(c["amount"]/prev*100 if prev>0 else None),
                             pct_max=(c["amount"]/j["metadata"]["total"]*100 if j["metadata"].get("total") else None)))
json.dump(rows,open("data/results/research/round8/scout-crypto/unlock_cliff_events_design.json","w"))
print("protocols with data",prot,"mapped to a Binance USDT perp symbol (by ticker, unverified collisions)",mapped)
print("cliff events pre-2024-07:",len(rows))
yr=lambda t:dt.datetime.fromtimestamp(t,dt.timezone.utc).year
def month(t): return dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime("%Y-%m")
live=[r for r in rows if r["sym"] and vm[r["sym"]][0]<=month(r["t"]) and r["pct_prev"] is not None and r["prev_cum"]>0]
print("events on coins whose perp existed that month:",len(live))
for th in (0.5,1,2,5):
    sel=[r for r in live if r["pct_prev"]>=th]
    by=collections.Counter(yr(r["t"]) for r in sel); days=len({(r["sym"],r["t"]//86400) for r in sel})
    print(f"  cliff >= {th}% of already-unlocked supply: {len(sel)} events, {days} coin-days, {len({r['sym'] for r in sel})} coins; by year {dict(sorted(by.items()))}")
cats=collections.Counter(r["cat"] for r in live if r["pct_prev"]>=1); print("categories (>=1%):",cats.most_common(8))
