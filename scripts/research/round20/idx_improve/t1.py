"""Do my versions of the round 19 books match theirs? Same rule, own simulator."""
from lib import *; import time
t = time.time(); L = leaders(); r, tr, i = run([L], full=True); print("one run", round(time.time() - t, 2)); show("leaders 2027 rule", r["2011":]); print(len(tr), tr.ret.mean().round(3), "invested", i["2011":].mean().round(2).to_dict())
t = time.time(); run([L]); print("rerun", round(time.time() - t, 2))
show("leaders 2x", run([L], k=2.)["2011":]); show("leaders 1bn", run([L], cap=1e9)["2011":]); show("leaders 5 names", run([leaders(K=5)])["2011":])
for sc in ("netsm", "neta", "nets2"): show(f"neural {sc} 10 week4 br40", run([neural(sc)])["2011":])
show("neural 1bn", run([neural()], cap=1e9)["2011":]); show("neural three", run([neural("netsm", 3, 4., -1.)])["2011":]); show("neural three 1bn", run([neural("netsm", 3, 4., -1.)], cap=1e9)["2011":])
for rk in ("mom", "calm", "sum"): show(f"trend {rk}", run([trend(rk)])["2011":])
ev = run(event())["2023-07":]; show("event", ev); show("event 1bn", run(event(), cap=1e9)["2023-07":]); show("event 2024+", ev["2024":])
