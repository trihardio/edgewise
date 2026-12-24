"""Event study of phrases in 8-Ks (press releases attached) for companies of $15m to $2bn: ph.py <name+name> ... ; first hit in 63 sessions"""
from lib22 import *
K8 = pd.read_parquet(UT / "k8.parquet", columns=["an", "j", "k", "items", "et"])
def hits(names):
    o = []
    for n in names.split("+"):
        fs = sorted((W / "fts").glob(f"{n}_20*.parquet")) or sorted((UT / "fts").glob(f"{n}_20*.parquet")); q = pd.concat([pd.read_parquet(x, columns=["an"]) for x in fs]).drop_duplicates(); o.append(q)
    q = pd.concat(o).drop_duplicates().merge(K8, on="an"); return q[(q.k > 25) & (q.k < T)]
def study(q, gap=63, hs=(1, 5, 10, 21, 42, 63, 126)):
    q = fresh(q.drop_duplicates(["j", "k"]), gap); m = np.array([MC[k - 1, j] for j, k in zip(q.j, q.k)]); q = q[(m >= 1.5e7) & (m < 2e9)]; return features(q[["j", "k", "items"]], hs)
BANDS = (("15-50m", 1.5e7, 5e7), ("50-300m", 5e7, 3e8), ("300m-1bn", 3e8, 1e9), ("1-2bn", 1e9, 2e9))
def table(e, nm, hs=(1, 5, 21, 63, 126)):
    e = e[e.p >= 1]
    for b, lo, hi in BANDS:
        q = e[(e.mc >= lo) & (e.mc < hi)]
        if len(q) < 25: continue
        print(f"{nm[:14]:14s} {b:9s} n{len(q):5d} day0 {100*q.gap.median():5.1f} |", " ".join("%d:%.1f(%.1f)" % (h, 100 * cm(q[f"g{h}"], q.k)[0], cm(q[f"g{h}"], q.k)[1]) for h in hs), "| x63 %.1f med %.1f win %.0f | to18 %.1f, 19on %.1f" % (100 * q.x63.clip(-1, 3).mean(), 100 * q.x63.median(), 100 * (q.x63 > 0).mean(), 100 * q.x63[q.y <= 2018].clip(-1, 3).mean(), 100 * q.x63[q.y > 2018].clip(-1, 3).mean()), flush=True)
if __name__ == "__main__":
    for a in sys.argv[1:]: table(study(hits(a)), a)
