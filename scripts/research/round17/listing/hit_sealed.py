import os
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
from pathlib import Path

import numpy as np
import passrun

f = Path(__file__).with_name("out") / "hit_sealed.txt"
S = {"H75": {"part_r": .75, "be_r": .75}, "H50": {"part_r": .5, "be_r": .5}, "live": {}}


def row(nm, x, days=None):
    w, l_ = x[x > 0].mean(), -x[x <= 0].mean()
    s = f"{nm:22} n{len(x):4} win {(x > 0).mean()*100:.1f}% (needs {100*l_/(w+l_):.1f}%) mean {x.mean():+.3f}R total {x.sum():+.1f}R PF {x[x > 0].sum()/-x[x <= 0].sum():.2f}"
    if days is not None:
        g, rng = [v.to_numpy() for _, v in x.groupby(days)], np.random.default_rng(1)
        s += f" 5th pct {np.percentile([np.concatenate([g[i] for i in rng.integers(0, len(g), len(g))]).mean() for _ in range(2000)], 5):+.3f}R"
    return s


if __name__ == "__main__":
    assert Path(__file__).with_name("FREEZE_hit.md").exists() and not f.exists(), "read once"
    L = []
    for nm, p in S.items():
        t = passrun.run_spec("x2", {"name": nm, "p": p}, "validation")
        t2 = passrun.run_spec("x2", {"name": nm, "p": p}, "validation", k=2.0)
        t.to_parquet(f.with_name(f"hit_{nm}.parquet"))
        L.append(row(f"{nm} all", t.R, t.time.dt.floor("D")))
        L.append(row(f"{nm} all, 2x cost", t2.R))
        b = t[t.exchange == "binance"]
        L.append(row(f"{nm} Binance", b.R, b.time.dt.floor("D")))
        L.append(row(f"{nm} Binance, 2x", t2[t2.exchange == "binance"].R))
        L.append("   Binance by year: " + "  ".join(f"{y}: win {(g > 0).mean()*100:.0f}% {g.mean():+.2f}R (n{len(g)})" for y, g in b.R.groupby(b.time.dt.year)))
    f.write_text("\n".join(L) + "\n")
    print("\n".join(L))
