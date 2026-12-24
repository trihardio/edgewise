"""The hand-made score (flow + the weight Flow Book v2 wants) with the clean facts, in the same pick book."""
from f1_book import *

z = np.load(H / "data/scores_clean.npz")
for u in (100, 200):
    m = TOP[u]
    a, b = pct(z["flow"], m), pct(z["floww"], m)
    sc = pct(np.where(m & (np.isfinite(a) | np.isfinite(b)), np.where(np.isfinite(a), a, .5) + np.where(np.isfinite(b), b, .5), np.nan), m)
    for nm, x in (("flow+floww clean", sc), ("flow clean", a), ("flow weight clean", b)):
        r = run(sc=x, stop=.98, target=.95, size="range")[0]
        print(u, f"{nm:20s}", st(r["2022":]), flush=True)
        if u == 200 and nm == "flow+floww clean":
            r["2022":].rename("ret").rename_axis("date").to_csv(H / "data/flowmix_clean.csv")
            np.save(H / "data/flowmix_score_clean.npy", x)
