"""Books on the walk-forward scores of ml1: which family, cut, hold, slots; 2016 on"""
from book22 import *
e = pd.read_parquet(W / "k8_tab.parquet"); z = np.load(W / f"ml_{sys.argv[1]}.npz"); e["hs"] = z["hs"]
def pick(fam, c, lo=4e7, hi=3e8, ex=None):
    r = z[fam]; m = (r > c) & (e.p0.values >= 2) & (e.hs.values < .015) & (e.mc.values >= lo) & (e.mc.values < hi)
    if ex is not None: m &= ex
    u = e[m].copy(); u["sc"] = r[m]; return u
if __name__ == "__main__":
    for fam in ("ern_mix", "all_mix"):
        for lo, hi in ((4e7, 3e8), (4e7, 1e9)):
            for c, H, n in ((.98, 42, 20), (.95, 42, 20), (.95, 21, 20), (.95, 63, 20), (.9, 42, 30)):
                r, i, t = book(pick(fam, c, lo, hi), H, n); line(f"{fam} {hi/1e6:.0f}m >{c} H{H} n{n}", r, i)
    r, i, t = book(pick("ern_mix", .95), 42, 20); line("ern >.95 H42 hedged", hedged(r, i)); print(len(t), "win", (t.ret > 0).mean().round(2), "mean", t.ret.mean().round(4)); r, i, t = book(pick("ern_mix", .95), 42, 20, cost=2); line("  2x cost", r, i)
