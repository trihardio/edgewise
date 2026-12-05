import json, glob, collections
D="/private/tmp/claude-501/s/262340811227/scratchpad/dl/em/"
a=json.load(open(D+"../arbitrum.json"))
print({k:(type(v).__name__, (list(v.keys())[:6] if isinstance(v,dict) else None)) for k,v in a["supplyMetrics"].items()} if isinstance(a["supplyMetrics"],dict) else a["supplyMetrics"])
print(str(a["supplyMetrics"])[:400])
d=a["documentedData"]["data"][3]["data"]; print(d[300],d[301],d[302]); print("monotone", all(d[i]["unlocked"]<=d[i+1]["unlocked"] for i in range(len(d)-1)))
print(str(a["documentedData"]["tokenAllocation"])[:200])
ev=a["metadata"]["unlockEvents"]; print(len(ev), json.dumps(ev[1])[:400])
# survey all files
keys=collections.Counter(); n_gecko=0; n_ev=0; n_dd=0
for f in glob.glob(D+"*.json"):
    j=json.load(open(f)); keys.update(j.keys())
    n_gecko+= bool(j.get("gecko_id")); n_ev+= bool(j.get("metadata",{}).get("unlockEvents")); n_dd+=bool(j.get("documentedData",{}).get("data"))
print("files",len(glob.glob(D+"*.json")),"with gecko_id",n_gecko,"with unlockEvents",n_ev,"documentedData",n_dd); print(keys.most_common(14))
