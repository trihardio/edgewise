"""Survivorship check: the pooled book on the exchange's own files (delisted stocks included) beside the same files cut to today's list; from 2022-12."""
from idx_book import *
B = Book(); F, f, Z = B.q["F"], B.fam, B.Z; g = lambda *n: np.any([F[f.index(x)] for x in n], 0); bad = g(*[x for x in f if x not in ("52w", "rl")]); live = set(pd.read_parquet(HERE.parents[1] / "round14/w1_idx_bear/cache/panel.parquet", columns=["sym"]).sym.unique()); L = np.array([s in live for s in Z["sym"]])[B.ev[:, 1]]
for e in ("t250ma100", "t60tr3", "t126ma100"):
    for n, m in (("official, all", bad), ("official, today's list", bad & L), ("random entries, all", B.q["rnd"])):
        r = B.run(m, e, 10, "resmom", "bull", start="2022-11-30", tv=.03); print(e, n, {k: round(float(v), 2) for k, v in st(r).items()}, yr(r))
