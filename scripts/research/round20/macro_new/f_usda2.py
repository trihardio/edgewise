"""Cold Storage and Cattle on Feed text reports, 1995 on, one slow request at a time."""
import json, re, sys, net
for k in sys.argv[1:] or ("cold", "cof"):
    F = [f for f in json.load(open(net.D / f"esmis_{k}.json"))["files"] if f.lower().endswith(".txt")]; bad = 0
    for i, f in enumerate(F):
        try: net.get("https://esmis.nal.usda.gov" + f, f"{k}/" + "_".join(f.split("/")[-2:]), timeout=60, wait=.4)
        except Exception as e: bad += 1; print(f, repr(e)[:80], flush=True)
        if i % 100 == 0: print(k, i, flush=True)
    print(k, "files", len(F), "failed", bad, flush=True)
