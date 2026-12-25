"""What my rebuilt series add to the six books under round 22's plan (mix22.py, the lab's caller p0.py; read only)."""
import sys, pandas as pd
from pathlib import Path
sys.dont_write_bytecode = True; D = Path(__file__).resolve().parent; S = {}
from base import *
z = np.load(D.parents[1] / "round22/review_coin_books_2/data/w.npz")["bad"]
for nm, f in (("live", None), ("both", "data/w_both_rep.npy")):
    w = np.load(D / "data/l1_w.npz")["live"].astype(float) if f is None else np.load(D / f).astype(float); w = ban(w, z)
    for c in (1., 2.): S[nm + "_roll", c] = roll_band(w, cost=c)[0]; S[nm + "_one", c] = account(w, .001, c)["2024-07-01":]
import lib; keep = dict(S); from bb import *
W = np.load(D / "data/bb_final_w.npy").astype(float)
for c in (1., 2.): keep["backup", c] = lib.account(W, .0005, c)["2022-06-01":"2026-11-30"]
sys.path.insert(0, str(D.parent / "flow_backup")); sys.modules.pop("lib"); sys.modules.pop("base", None); from p0 import *
for q in ("live_roll", "both_roll", "live_one", "both_one"): add(q, keep[q, 1.], keep[q, 2.], h=.5, crash=.253, g=.9); M.PROXY[q] = "lean_hist"
add("backup", keep["backup", 1.], keep["backup", 2.], h=.5, crash=.33, g=1.5)
sw = lambda **k: [k.get(a, a) for a in M.N6]; no = [a for a in M.N6 if a not in ("flowc", "lean_two")]
judge({q: sw(lean_two=q) for q in ("live_roll", "both_roll", "live_one", "both_one", "backup")} | {"backup only coin book": no + ["backup"], "lean only coin book": no + ["lean_two"]})
