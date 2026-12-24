"""The gap on 2 January 2020 and on split days: the lab's account counts quoted shares, and the quoted price changes scale there. Then the lab's own simulator with that one line repaired."""
import sys, pathlib; ME = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ME.parent / "picks_idx")); sys.dont_write_bytecode = True; sys.argv = ["persist.py", "none"]
from persist import *
import book as K; ME = pathlib.Path("scripts/research/round22/review_picks_idx").resolve()  # the lab's star import replaces ME with its own folder; run from the project root
R_, C_ = np.asarray(K.A["R"]), np.asarray(K.A["C"]); nm = np.load(D / "names.npy")
i = days.get_loc(pd.Timestamp("2020-01-02")); k = K.KF[:, i] / K.KF[:, i - 1]; g = np.isfinite(k); print("stocks whose quoted price changes scale on 2 Jan 2020 by over 20%:", int((abs(k[g] - 1) > .2).sum()), "of", int(g.sum()), "examples", {nm[j]: (round(float(K.CF[j, i - 1] / K.KF[j, i - 1]), 1), round(float(K.CF[j, i] / K.KF[j, i]), 1)) for j in np.flatnonzero(g & (abs(k - 1) > .2))[:6]})
for d in ("2022-12-02", "2024-07-18", "2025-01-03", "2021-07-30", "2021-01-11", "2022-01-10"):
    t = days.get_loc(pd.Timestamp(d)); q = K.KF[:, t] / K.KF[:, t - 1]; q = np.where(L[t - T0 - 1], q, np.nan); print(d, {nm[j]: (int(K.CF[j, t - 1] / K.KF[j, t - 1]), int(K.CF[j, t] / K.KF[j, t]), f"total return {100 * (K.CF[j, t] / K.CF[j, t - 1] - 1):+.1f}%") for j in np.flatnonzero(abs(q - 1) > .3)})
o = top(form("six 5%"), L); inf = []; r = K.run(o, 20, 1 / 20, start=2013, skip=True, info=inf); print("lab's version six 5%|1|20|none on 2020-01-02:", round(float(r["2020-01-02"]), 4)); held = [nm[j] for j, a, b, x in inf if a < i <= b]; print("held over the new year", {n: round(float(k[list(nm).index(n)]), 3) for n in held})
src = (ME.parent / "picks_idx/book.py").read_text(encoding="utf-8"); a = src.index("def run("); b = src.index("def stat("); s = src[a:b]
# the repair: q counts table units (quoted shares divided by the scale of the buying day), so a split, a rights issue or the change of source moves nothing
for x, y, n in (("px = A[\"O\"][j, t] / KF[j, t]; g = q * (px - cx * tick(px)) *", "px = A[\"O\"][j, t] / KF[j, t]; g = q * KF[j, t] * (px - cx * tick(px)) *", 1), ("g = q * CF[j, t] / KF[j, t] * .5", "g = q * CF[j, t] * .5", 1), ("pos.append([j, q, t + h", "pos.append([j, q / KF[j, t], t + h", 1), ("v = sum(p[1] * CF[p[0], t] / KF[p[0], t] for p in pos)", "v = sum(p[1] * CF[p[0], t] for p in pos)", 1)): assert s.count(x) == n, x; s = s.replace(x, y)
ns = dict(vars(K)); exec(s, ns); fixed = ns["run"]; print("same version repaired, 2020-01-02:", round(float(fixed(o, 20, 1 / 20, start=2013, skip=True)["2020-01-02"]), 4))
def grid(run, **kw):
    R = []
    for f, w in itertools.product(FORMS, SM):
        o = top(smooth(form(f), w), L)
        for h, g in itertools.product(HOLD, GT): R.append(run(np.where((M["breadth"] >= .4)[:, None], o, -1) if g == "b40" else o, h, 1 / 20, start=2013, skip=True, **kw)); 
    return np.stack([x.to_numpy("float32") for x in R]), np.array([x.attrs["inv"] for x in R]), R[0].index
def chain_(r, inv, dd, pick=None, k=15, cost=.016):
    y = dd.year.to_numpy(); ch = r if pick is None else pick; a = np.zeros(len(dd)); old = set()
    for Y in range(2016, 2027): s = ch[:, y < Y]; b = np.argsort(-(s.mean(1) / s.std(1)))[:k]; q = np.flatnonzero(y == Y); a[q] = r[b][:, q].mean(0); a[q[0]] -= len(set(b) - old) / k * inv[b].mean() * cost * (1 if old else .5); old = set(b)
    x = pd.Series(a, dd)[dd.year >= 2016]; x.attrs["inv"] = 0.; return x
z = np.load(D / "persist.npz"); K.show("lab, as saved", chain_(z["r"], z["inv"], pd.DatetimeIndex(z["days"])))
r, inv, dd = grid(fixed); x = chain_(r, inv, dd); K.show("lab's code, share count repaired", x); np.save(ME / "data/fixed_grid.npy", r); x.rename("ret").rename_axis("date").to_csv(ME / "returns_new_three_account_corrected.csv")
r2, _, _ = grid(fixed, cx=2.); K.show("  repaired, 2x costs", chain_(r2, inv, dd, r, cost=.032)); r3, _, _ = grid(fixed, delay=1); K.show("  repaired, a day late", chain_(r3, inv, dd, r)); r4, _, _ = grid(fixed, cap=1e9); K.show("  repaired, Rp 1 bn", chain_(r4, inv, dd, r))
