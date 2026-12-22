"""Year-end rebound: rolling choice, checks, returns file and this year's list."""
import numpy as np, pandas as pd, pathlib, warnings; warnings.filterwarnings("ignore")
from tax2 import *
T = pd.read_pickle(pathlib.Path(__file__).parent / "data/tax_cells.pkl"); A = T.xs("ALL"); T = T.drop("ALL"); pick = {}
for y in range(2014, 2026): h = T.loc[:, :y - 1]; pick[y] = (h.mean(axis=1) / (h.std(axis=1) + .05)).idxmax()
ch = pd.Series({y: T.loc[c, y] for y, c in pick.items()}); mk = pd.Series({y: A.loc[(0,) + c[2:], y] for y, c in pick.items()}); al = T.loc[:, 2014:].mean()
for n, s in (("chain", ch), ("same-floor market", mk), ("all 4536 cells averaged", al)): print(f"{n:24} mean {100*s.mean():.1f}% a December, win {(s>0).mean():.2f}, worst {100*s.min():.0f}%, t {s.mean()/s.std()*len(s)**.5:.1f}", (100 * s).round(1).to_dict())
print("chain without best year %.1f%%" % (100 * ch.drop(ch.idxmax()).mean())); print({y: c for y, c in list(pick.items())[-3:]})
