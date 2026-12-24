"""Do chart patterns add anything to the ranking? Every pattern against (1) all coins of the same day, (2) coins of the same day in the same fifth of the ranking, (3) the other best picks of the day."""
import sys

from rank import *

F = np.load(H / "data/fwd.npz")
sc = combined(COMBOS["flow+floww"], TOP[200])
use = (days >= "2022")[:, None]
PT = {}
for p in range(4):
    z = np.load(H / f"data/pat_{p}.npz")
    for k in z.files:
        if k != "idx":
            PT.setdefault(k, np.zeros((len(days), len(coins)), "float32"))[:, z["idx"]] = z[k]
if __name__ == "__main__":
    yr = days.year.to_numpy()
    tests = {k: PT[k] > 0 for k in PT if k[:2] in ("L_", "S_") and k[2:] != "checks"}
    tests |= {f"L_{k}_fired": PT[f"{k}_fired"] > 0 for k in ("donchian", "squeeze", "crash")} | {f"L_{k}_row": np.nan_to_num(PT[f"{k}_share"]) >= .6 for k in ("donchian", "squeeze", "crash")}
    tests |= {f"{g}_checks{n}+": PT[f"{g}_checks"] >= n for g in "LS" for n in (4, 5)}
    rows = []
    for h in (3, 7):
        r = np.where(use & np.isfinite(sc), F[f"ret{h}"] - F[f"fund{h}"], np.nan).astype(float)
        r = np.clip(r, -1, 3)
        b5 = np.where(np.isfinite(sc), np.minimum((sc * 5).astype(int), 4), -1)
        bm = np.full(r.shape, np.nan)
        for q in range(5):
            x = np.where(b5 == q, r, np.nan)
            bm = np.where(b5 == q, np.nanmean(x, 1, keepdims=True), bm)
        al = np.nanmean(r, 1, keepdims=True)
        for k, m in tests.items():
            g = 1 if k[0] == "L" else -1
            good = (sc >= .9) if g > 0 else (sc <= .1)
            m = m & np.isfinite(r)
            a = np.nanmean(np.where(m, g * (r - al), np.nan), 1)
            b = np.nanmean(np.where(m, g * (r - bm), np.nan), 1)
            c = np.nanmean(np.where(m & good, g * r, np.nan), 1) - np.nanmean(np.where(~m & good, g * r, np.nan), 1)
            (m1, t1, n1), (m2, t2, _), (m3, t3, n3) = nw(a, h), nw(b, h), nw(c, h)
            rows.append(dict(h=h, pattern=k, coins=round(m.sum() / max(1, m.any(1).sum()), 1), days=n1, alone=100 * m1, t=t1, on_top=100 * m2, t2=t2, in_best=100 * m3, t3=t3, d3=n3,
                             yrs=" ".join(f"{100 * np.nanmean(b[yr == y]):+.1f}" for y in range(2022, 2027))))
    T = pd.DataFrame(rows).round(2)
    T.to_csv(H / "data/p1.csv", index=False)
    print(len(T), "tests; |t| over 3.4 needed for one lucky find in 20 tries of the lot")
    print(T[T.h == 7].sort_values("t2").drop(columns="h").to_string(index=False))
