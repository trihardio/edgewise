import json, sys
D = json.load(open(sys.argv[1])); pat = sys.argv[2:] 
for k, v in D.items():
    if all(p in k for p in pat): print(k, "|", " ".join(f"{a}={b}" for a, b in v.items() if a not in ("cal", "years", "expo", "be")), "|", " ".join(f"{str(y)[-2:]}:{x:g}" for y, x in v.get("years", {}).items()))
