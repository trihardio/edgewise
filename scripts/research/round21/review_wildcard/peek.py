import json,glob,collections
D="scripts/research/round21/wildcard/data/"
for s in ["KXAAAGASD","KXDIESELD"]:
    M=[]
    for f in sorted(glob.glob(D+f"mk/{s}_*.json")):
        j=json.load(open(f)); m=j.get('m') or j.get('markets') or []
        M+=m
    print(json.dumps(M[0])[:400]); print(json.dumps(M[-1])[:400])
    ev=collections.defaultdict(dict)
    for m in M: ev[m['e']][m['t']]=m
    k=sorted(ev,key=lambda e:list(ev[e].values())[0]['c'])
    print(len(M),len(ev),k[:3],k[-3:])
    print(sorted(collections.Counter(list(v.values())[0]['c'][:7] for v in ev.values()).items()))
    print(collections.Counter(list(v.values())[0]['c'][11:16] for v in ev.values()))
