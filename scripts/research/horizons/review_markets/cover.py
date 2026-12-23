"""From the stored test rows: coverage per market with a block interval, which side the misses fell on, and the width that would have held 80%."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from score import FAM, H, OUT, boot

for fam in sys.argv[1:] or ["equity"]:
    for sp, hs in H.items():
        o = pd.read_parquet(OUT / f"markets_test_{fam}_{sp}.parquet")
        days = max(30, hs[fam == "crypto"] * (1 if fam == "crypto" else 1.4))
        o["low"], o["high"] = o.y < o.q0, o.y > o.q4
        o["in50"] = (o.y >= o.q1) & (o.y <= o.q3)
        ins = ~(o.low | o.high)
        b = boot(o.date, ins * 1., days)
        # the factor on the distance from the middle that leaves 80% inside
        r = np.where(o.y > o.q2, (o.y - o.q2) / (o.q4 - o.q2), (o.q2 - o.y) / (o.q2 - o.q0))
        by = o.assign(ins=ins).groupby("key").ins.mean() * 100
        print(f"{fam} {sp} held {100 * ins.mean():.1f} [{100 * b[0]:.0f} {100 * b[1]:.0f}] below {100 * o.low.mean():.1f} above {100 * o.high.mean():.1f} "
              f"50%band {100 * o.in50.mean():.1f} width needed x{np.quantile(r, .8):.2f} | " + " ".join(f"{k}:{v:.0f}" for k, v in by.items()))
