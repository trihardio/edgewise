"""Second look at crops: signals not yet in the price, crops against each other, soybean flow on meal and oil, simple blends."""
from crops import *
F = {k: v.astype(float) for k, v in pd.read_pickle(D / "crops.pkl").items()}; R = R0.reindex(DAYS)
lev = lambda p: [f"{p} {n}w" for n in (4, 13, 26, 52)]
def mean(ks, M=F): return unit(sum(M[k].fillna(0) for k in ks).where(M[ks[-1]].notna()) / len(ks))
A = {"flow 12": mean(lev("insp") + lev("shipped") + lev("sales")), "flow insp+sales levels, owed": mean(lev("insp") + lev("sales") + ["owed", "sold and shipped log"])}
b = A["flow 12"]; hasb = b.notna(); A["flow, inspections until sales exist"] = b.where(hasb, F["blend insp"])
tr = lambda n: unit((R / vol(R).shift(1) * ANN)[CROP].rolling(n, min_periods=int(.8 * n)).sum())
base = A["flow, inspections until sales exist"]
for n in (21, 63, 126): A[f"flow less price move {n}d"] = unit(base - .5 * tr(n)); A[f"flow, only when price move {n}d disagrees"] = base.where(np.sign(base) != np.sign(tr(n)), 0).where(base.notna()); A[f"flow, only when price move {n}d agrees"] = base.where(np.sign(base) == np.sign(tr(n)), 0).where(base.notna())
A["crops against each other"] = base.sub(base.mean(axis=1), axis=0).where(base.notna()); A["common part of all crops"] = pd.DataFrame({c: base.mean(axis=1) for c in CROP})
A["long only"] = base.clip(lower=0); A["short only"] = base.clip(upper=0); A["strong only, over 1"] = base.where(base.abs() > 1, 0).where(base.notna())
s = base["SOYBEAN"]; A["soy flow on meal and oil"] = pd.DataFrame({"SOYMEAL": s, "SOYOIL": s}); A["flow on six markets"] = base.assign(SOYMEAL=s, SOYOIL=s); A["corn flow on cattle, hogs (dear feed)"] = pd.DataFrame({"LIVECOW": -base.CORN, "LEANHOG": -base.CORN}); A["corn flow on oats"] = pd.DataFrame({"OATIES": base.CORN})
for c in CROP: A[f"one market, {c}"] = base[[c]]
for k, f in A.items(): test("crop blend", k, f)
print("later fills, flow until sales exist:", {l: round(sr(live(run(size(base), lag=l))), 2) for l in (1, 2, 3, 7, 12, 22)})
print("signal shifted in time, 200 times:", np.round(np.percentile([sr(run(size(base.apply(lambda q: pd.Series(np.roll(q.to_numpy(), z), q.index))), k=1.)["1992":]) for z in np.random.default_rng(1).integers(500, 8500, 200)], [5, 50, 95, 100]), 2), "real", round(sr(run(size(base))["1992":]), 2))
pd.to_pickle({k: v.astype("float32") for k, v in A.items()}, D / "crops2.pkl")
