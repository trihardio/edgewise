"""WASDE, Crop Production, Grain Stocks and crop progress release dates and files from USDA's ESMIS archive."""
import re, sys, net, json, pandas as pd
PUB = dict(wasde="world-agricultural-supply-and-demand-estimates", stocks="grain-stocks", planting="prospective-plantings", acreage="acreage", hogs="quarterly-hogs-and-pigs", cof="cattle-feed", cold="cold-storage")
def dates(k):
    s, files = set(), {}
    for pg in range(0, 60):
        t = net.get(f"https://esmis.nal.usda.gov/publication/{PUB[k]}?page={pg}", f"esmis/{k}_{pg}.html", timeout=90, wait=1).decode("utf8", "ignore")
        a = set(re.findall(rf'/publication/{PUB[k]}/(\d{{4}}-\d\d-\d\d)', t))
        for f in re.findall(r'href="([^"]*release-files[^"]*)"', t): files[f] = 1
        if not a - s: break
        s |= a
    print(k, len(s), min(s), max(s), pg, len(files), flush=True); json.dump(dict(dates=sorted(s), files=sorted(files)), open(net.D / f"esmis_{k}.json", "w"))
for k in sys.argv[1:] or PUB:
    try: dates(k)
    except Exception as e: print(k, repr(e)[:120], flush=True)
