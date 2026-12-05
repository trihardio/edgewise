"""Blocked fills over the whole grid: entries that waited / never filled, exits that waited (down-locked), per idea and window."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import core
import prereg as PR
from sim import Cost

G = core.get_G()
res = {}
for idea, eg in (("I1", PR.I1_EXITS), ("I2", PR.I2_EXITS)):
    cand = core.superset(G, idea)
    inwin = {"train": core.win_mask(G, PR.TRAIN)[cand], "val": core.win_mask(G, PR.VAL)[cand]}
    tot = {w: {"signals": int(m.sum()), "entry_waited": 0, "entry_never_filled": 0, "exits": 0, "exits_blocked": 0, "stop_blocked": 0, "end_of_data": 0} for w, m in inwin.items()}
    n_ex = 0
    for ep in PR.grid(eg):
        o = core.simulate(G, cand, core.exit_of(ep), Cost())
        n_ex += 1
        for w, m in inwin.items():
            t = tot[w]
            if n_ex == 1:
                t["entry_waited"] += int((m & (o["wait"] > 0)).sum())
                t["entry_never_filled"] += int((m & (o["why"] == 2)).sum())
            ok = m & o["ok"]
            t["exits"] += int(ok.sum())
            t["exits_blocked"] += int((ok & (o["xblock"] > 0)).sum())
            t["stop_blocked"] += int((ok & (o["reason"] == 6)).sum())
            t["end_of_data"] += int((ok & (o["reason"] == 4)).sum())
    res[idea] = tot
# lock threshold sensitivity: down bars with high == low and a move in [-7%, -6%) or up in [6%, 7%) (not counted as locks)
app = core.floor_mask(G, "app")
flat = G.h == G.l
w = core.win_mask(G, (PR.TRAIN[0], PR.VAL[1])) & app
res["near_lock_bars_app_floor"] = {"down -7..-6% flat": int((w & flat & (G.ret > -0.07) & (G.ret <= -0.06)).sum()),
                                   "down <=-7% flat (counted locks)": int((w & G.lock_dn).sum()),
                                   "up 6..7% flat": int((w & flat & (G.ret >= 0.06) & (G.ret < 0.07)).sum()),
                                   "up >=7% flat (counted locks)": int((w & G.lock_up).sum())}
(core.OUT / "blocked.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res))
