"""Every WASDE text report (USDA ESMIS archive, 1995 on), one small file at a time; then the release dates of the livestock reports."""
import json, net
fs = [f for f in json.load(open(net.D / "esmis_wasde.json"))["files"] if f.endswith(".txt") and "readme" not in f]; bad = 0
for i, f in enumerate(fs):
    try: net.get("https://esmis.nal.usda.gov" + f, "wasde/" + "_".join(f.split("/")[-3:]), timeout=90, wait=.5)
    except Exception as e: bad += 1; print(f, repr(e)[:90], flush=True)
    if i % 40 == 0: print(i, len(fs), bad, flush=True)
import f_wasde
