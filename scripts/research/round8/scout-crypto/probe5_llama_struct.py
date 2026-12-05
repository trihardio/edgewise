import urllib.request, json
UA={"User-Agent":"edgewise-research-scout/1.0"}
D="/private/tmp/claude-501/s/262340811227/scratchpad/dl/"
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
b=json.loads(get("https://defillama-datasets.llama.fi/emissionsBreakdown")); json.dump(b,open(D+"breakdown.json","w"))
print("protocols in breakdown",len(b)); k=list(b)[0]; print(k, {a:(type(v).__name__) for a,v in b[k].items()})
print({a:v for a,v in b[k].items() if a not in("emission",)} if True else "")
a=json.loads(get("https://defillama-datasets.llama.fi/emissions/arbitrum")); json.dump(a,open(D+"arbitrum.json","w"))
print(list(a.keys()))
dd=a["documentedData"]; print(list(dd.keys()))
print("labels",[x["label"] for x in dd["data"]])
x=dd["data"][0]; print(x["label"],len(x["data"]),x["data"][0], x["data"][1])
print({k:v for k,v in a["metadata"].items() if k!="events"} if "metadata" in a else None)
print("events", json.dumps(a["metadata"].get("events"))[:300] if "metadata" in a else None)
print({k:(v if not isinstance(v,(list,dict)) else type(v).__name__) for k,v in a.items()})
