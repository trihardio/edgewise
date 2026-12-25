"""Night half: where to buy and where to sell. Extended-hours bars of the fund itself. A bar's open is a printed trade; no print in the bar means the next one (bfill)."""
import warnings; warnings.filterwarnings("ignore")
import sys, numpy as np, pandas as pd
import shares, lib, nb, system
from shares import KEEP, sec
B0 = lib.B0
def run(t):
    p = shares.market(t); g = p.g; z = np.load(shares.D / f"grid_{shares.TAGS[t]}.npz"); op = pd.DataFrame(g.open).bfill(axis=1).to_numpy(); C = p.x
    votes = lambda e: np.mean([(C[:, e] < C[:, e - m // 5]) * 1. for m in system.WIN], 0)
    f = np.r_[np.nan, np.ones(len(p.O) - 1)] * g.after_full; prev = lambda a: np.r_[np.nan, a[:-1]]; fee = sec(g.days); div = KEEP * p.div
    ent = {"signal 15:45, closing auction": (74, C[:, 77]), "signal 15:50, closing auction": (75, C[:, 77]), "signal 15:55, closing auction": (76, C[:, 77]), "signal 16:00, buy 16:00": (77, p.fill[:, 78]), "signal 16:00, buy 16:05": (77, op[:, B0 + 79]), "signal 16:00, buy 16:15": (77, op[:, B0 + 81]), "signal 16:00, buy 17:00": (77, op[:, B0 + 90]), "signal 15:55, buy 15:55": (76, p.fill[:, 77])}
    ex = {"04:00": 120, "07:00": 156, "08:00": 168, "08:35": 175, "09:00": 180, "09:25": 185, "09:30": 186, "09:35": 187, "10:00": 192, "10:30": 198}
    rows = []
    def one(name, v, b, s):
        r = v * ((s + div) / b - 1) - v * (.04 / s + fee); r = pd.Series(np.nan_to_num(r * (f == 1)), g.days); rows.append((name, *[round(nb.sh(r[a:b2]), 2) for a, b2 in (("2017", "2022"), ("2023", "2026"), ("2017", "2026"))], round(r.mean() * 1e4, 2)))
    for n, (e, b) in ent.items(): one(n + ", sell 09:30", prev(votes(e)), prev(b), p.O)
    for n, k in ex.items(): one(f"signal 16:00, buy 16:00, sell {n}", prev(votes(77)), prev(p.fill[:, 78]), op[:, k])
    one("signal 15:55, closing auction, sell 09:35", prev(votes(76)), prev(C[:, 77]), op[:, 187])
    print(shares.TAGS[t]); print(pd.DataFrame(rows, columns=["how", "17-22", "23-26", "all", "bp a day"]).to_string(index=False))
for t in sys.argv[1:]: run(t)
