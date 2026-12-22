"""Cut every input at a date and rebuild: the book's returns before the cut must not change (the last 10 sessions are left out: exits planned on an ex-date after the cut)."""
import sys, numpy as np, pandas as pd, ix
CUT = pd.Timestamp("2025-09-30"); full = ix.load
import idx_book as B; k = dict(P=(.05, True, 90, .25), H=(.08, 60, False)); a = B.book(B.events(**k), 20, start="2024-01-02")[0]
def cut():
    m = full(); q = m["C"].index <= CUT; return {n: v[q] for n, v in m.items()}
ix.load = cut
import ix_ann_map; ix_ann_map.x = ix_ann_map.x[ix_ann_map.x.t <= CUT]; import ix_divhunt; ix_divhunt.DV = ix_divhunt.DV[ix_divhunt.DV.day <= CUT]
del sys.modules["idx_book"]; import idx_book as B2; b = B2.book(B2.events(**k), 20, start="2024-01-02")[0]
d = (a.reindex(b.index) - b).abs()[:-10]; print("sessions", len(d), "largest difference", float(d.max())); assert d.max() < 1e-9
