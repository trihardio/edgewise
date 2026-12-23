import pandas as pd, panel, lib
from t1 import *
F, M, u = ingredients(); x = lib.book(m, F*M, n=10, every=20, start="2020-08-03", gate=tide > .6)[0]; x.rename("ret").rename_axis("date").to_csv(panel.H/"out/tide_draft.csv")
