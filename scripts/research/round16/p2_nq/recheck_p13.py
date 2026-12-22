"""Re-decides passes 1-3 with the 4-decimal score (end equity) to show no pick or verdict changes; choose only, plus the
check of the pick that was already run."""
import json, warnings
warnings.filterwarnings("ignore")
import base as B, passrun as PR
prev = {("S1", 1): {}, ("S1", 2): {}, ("S1", 3): {}, ("S2", 1): {}, ("S2", 2): {"body_min": 0.25}, ("S2", 3): {"body_min": 0.25}}
for (st, k), pp in prev.items():
    cands = json.load(open(f"cands/{st}_p{k}.json"))
    run = PR.RUN[st]
    pc = B.score(run(pp), "choose")
    res = {n: B.score(run(PR.merge(pp, c["delta"])), "choose") for n, c in cands.items()}
    elig = [n for n, s in res.items() if (lambda o: (o["ret_up"] or o["dd_down"]) and o["trades_ok"])(B.counts(pc, s))]
    pick = max(elig or res, key=lambda n: res[n]["ret_yr"])
    old = json.load(open(f"out/pass_{st}_{k}.json"))
    print(st, k, "prev", pc["ret_yr"], "elig", elig, "pick", pick, "old pick", old["pick"], "old counted", old["counted"])
