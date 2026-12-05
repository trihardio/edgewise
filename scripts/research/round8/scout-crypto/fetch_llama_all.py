"""Fetch every DefiLlama emissions dataset (free static JSON behind the unlocks page) to a scratch dir. Polite: 0.4s between calls."""
import urllib.request, json, time, os, sys
UA={"User-Agent":"edgewise-research-scout/1.0"}
D="/private/tmp/claude-501/s/262340811227/scratchpad/dl/"
b=json.load(open(D+"breakdown.json"))
os.makedirs(D+"em",exist_ok=True)
ok=bad=0
for k in b:
    f=D+"em/"+k+".json"
    if os.path.exists(f): ok+=1; continue
    try:
        x=urllib.request.urlopen(urllib.request.Request("https://defillama-datasets.llama.fi/emissions/"+k,headers=UA),timeout=60).read()
        open(f,"wb").write(x); ok+=1
    except Exception as e:
        bad+=1; print("ERR",k,str(e)[:60],flush=True)
    time.sleep(0.4)
print("done ok",ok,"bad",bad)
