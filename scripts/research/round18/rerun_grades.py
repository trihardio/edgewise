"""Rerun every saved IDX batch at today's costs and rules, same stocks and dates, one at a time. Prints one line each."""
import csv, glob, json, sys, time

from edgewise.backtest import batch, grade
from edgewise.strategies.spec import load_spec

R18 = grade.ROOT / "scripts/research/round18"
slugs = [r["slug"] for r in csv.DictReader(open(R18 / "audit/final.csv")) if r["slug"].startswith("idx-")]
saved = {}
for p in glob.glob(str(grade.ROOT / "data/results/batch/*.json")):
    j = json.load(open(p))
    slug = str(j.get("spec"))[11:-5]
    if j.get("status") == "done" and slug in slugs and j["universe"] != "custom" and (j.get("detail") or {}).get("gates") \
            and "slippage_ticks" not in (j.get("costs") or {}) and j["started"] > saved.get(slug, {"started": 0})["started"]:
        saved[slug] = j
for slug in (sys.argv[1:] or slugs):
    j = saved.get(slug)
    if j is None:
        print(slug, "no old batch to rerun", flush=True)
        continue
    t = time.time()
    job = batch.start_job(load_spec(grade.ROOT / j["spec"]), j["mode"], [(r["symbol"], r.get("name") or "") for r in j["rows"]],
                          j["universe"], j["start"], j["oos"], j["filter"], j.get("end"))
    while (new := batch.get_job(job))["status"] == "running":
        time.sleep(3)
    s = new.get("summary") or {}
    print(slug, new["status"], new.get("error") or "", f"{j['summary'].get('pooled_expectancy_r')} -> {s.get('pooled_expectancy_r')}",
          f"{len(j['rows'])}/{len(new['rows'])} stocks {time.time() - t:.0f}s", flush=True)
