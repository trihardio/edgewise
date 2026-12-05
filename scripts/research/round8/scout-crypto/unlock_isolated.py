"""From the design-window cliff event table: isolate events (no other >=X% cliff on the same coin within +/-14 days), count by year."""
import json, collections, datetime as dt
rows=json.load(open("data/results/research/round8/scout-crypto/unlock_cliff_events_design.json"))
vm=json.load(open("/private/tmp/claude-501/s/262340811227/scratchpad/vision_months.json"))
mon=lambda t: dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime("%Y-%m")
live=[r for r in rows if r["sym"] and vm[r["sym"]][0]<=mon(r["t"]) and r["pct_prev"] and r["prev_cum"]>0]
# merge same coin-day
cd=collections.defaultdict(float)
for r in live: cd[(r["sym"],r["t"]//86400)]+=r["pct_prev"]
for th in (1,2,5):
    ev=sorted((s,d,p) for (s,d),p in cd.items() if p>=th)
    by=collections.defaultdict(list)
    for s,d,p in ev: by[s].append(d)
    iso=[(s,d,p) for s,d,p in ev if not any(abs(d-x)<=14 and x!=d for x in by[s])]
    yrs=collections.Counter(dt.datetime.fromtimestamp(d*86400,dt.timezone.utc).year for s,d,p in iso)
    # median size, and share that are first-ever unlock for the coin within 90 days of TGE (prev_cum small)
    print(f">={th}%: coin-days {len(ev)}, isolated(+/-14d) {len(iso)}, coins {len({s for s,_,_ in iso})}, by year {dict(sorted(yrs.items()))}")
# ticker collision check: how many gecko ids map to the same perp symbol
m=collections.defaultdict(set)
for r in rows:
    if r["sym"]: m[r["sym"]].add(r["gecko"])
print("perp symbols mapped from >1 gecko id (collisions):",sum(1 for s,g in m.items() if len(g)>1),"of",len(m), [ (s,sorted(g)) for s,g in m.items() if len(g)>1][:5])
