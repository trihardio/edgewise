# ruff: noqa  (exploratory research script, kept as the record of what was tested; see RESEARCH_LOG.md)
import sys; sys.path.insert(0, sys.argv[1])
from research_common import *
p, f, lab = load()
liq = f["liquid"]; idx = liq.index; ism = is_mask(idx)
feats = [k for k in f if k not in ("liquid", "value20")]
def ic(fe, la):
    a = f[fe].where(liq)[ism]; b = lab[la][ism]
    r = a.rank(axis=1).corrwith(b.rank(axis=1), axis=1)   # daily cross-sectional Spearman
    return r.dropna()
print(f"IS days {int(ism.sum())}  liquid/day median {int(liq[ism].sum(axis=1).median())}")
print(f"{'feature':9s} | " + " | ".join(f"{la:>14s}" for la in ("gap1","o2c1","c2c1","sw5","sw10")))
for fe in feats:
    row = []
    for la in ("gap1","o2c1","c2c1","sw5","sw10"):
        r = ic(fe, la); row.append(f"{r.mean():+.3f} t{r.mean()/r.std()*np.sqrt(len(r)):+5.1f}")
    print(f"{fe:9s} | " + " | ".join(f"{x:>14s}" for x in row))
print("\nyearly IC vs o2c1 and sw5 (sign stability):")
for fe in feats:
    r1, r5 = ic(fe, "o2c1"), ic(fe, "sw5")
    y1 = r1.groupby(r1.index.year).mean(); y5 = r5.groupby(r5.index.year).mean()
    print(f"{fe:9s} o2c1 " + " ".join(f"{y}:{v:+.3f}" for y, v in y1.items()) + "  | sw5 " + " ".join(f"{y}:{v:+.3f}" for y, v in y5.items()))
# base rates
c, o = p["close"], p["open"]
for la in ("gap1","o2c1","c2c1","sw5"):
    x = lab[la].where(liq)[ism].stack()
    print(f"base {la}: mean {x.mean()*100:+.3f}%  median {x.median()*100:+.3f}%  >0 {100*(x>0).mean():.1f}%  n {len(x)}")
