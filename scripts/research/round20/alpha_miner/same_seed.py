"""The saved formula lists come back from their seeds."""
from am import *
import pickle
P = Panel(); FLOW = ("tk", "tkus", "tkasia", "tkup", "tkdn", "nbuy", "fc", "fu", "pr", "bs", "st"); KN = [(O["NEUK"], len(P.names) - 3, 3)]
for t in ("1_150", "12_150", "2new_150", "11new_150", "31new_150", "32new_150"):
    F = pickle.load(open(ME / f"data/s1_{t}.pkl", "rb")); k = dict(skip=FLOW, end=KN, modes=((0, .7), (3, .3))) if "new" in t else {}; print(t, Grammar(P, int(t.split("_")[0].replace("new", "")), **k).many(len(F)) == F)
