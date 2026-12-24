"""Flow and curve together: a wanted crop should also be dear for delivery now. Curve = annual carry of round 19's panel (extended file after March 2024 if it has it)."""
from lib import *
M19 = H.parents[1] / "round19/macro/data"; C6 = ["CORN", "SOYBEAN", "WHEAT", "REDWHEAT", "SOYMEAL", "SOYOIL"]
def rd(p): q = pd.read_parquet(M19 / f"{p}_carry.parquet", columns=C6).astype(float); q.index = q.index.astype("datetime64[ns]"); return q
a, e = rd("p"), rd("e"); print("carry days by year", e.notna().groupby(e.index.year).sum().loc[1990:].iloc[::4].T.to_string()); print("last", {c: str(e[c].last_valid_index())[:10] for c in C6})
k = e.reindex(DAYS).ffill(limit=10); X = pd.read_pickle(D / "crops2.pkl"); b = X["flow on six markets"].astype(float)[C6]; F = pd.read_pickle(D / "crops.pkl"); fo = b[["CORN", "SOYBEAN", "WHEAT", "REDWHEAT"]]
S = {}
for n in (500, 1250, 2500): S[f"carry above its {n} day mean"] = k - k.rolling(n, min_periods=n // 3).mean()
for n in (63, 126, 252): S[f"carry up over {n} days"] = k.rolling(10).mean().diff(n)
if __name__ == "__main__":
    for nm, c in S.items():
        have = c.notna() & b.notna(); ag = np.sign(c) == np.sign(b)
        test("flow and curve", f"agree, {nm}", b.where(ag, 0).where(have)); test("flow and curve", f"disagree, {nm}", b.where(~ag, 0).where(have)); test("flow and curve", f"any, same days, {nm}", b.where(have)); u = unit(c); test("flow and curve", f"sum of both, {nm}", unit(b + u).where(have))
