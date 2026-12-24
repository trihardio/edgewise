"""Joins the last filed report's facts (round 20's evt2, 98 facts, known the evening of session a) to every release. -> data/feat2.parquet"""
from lab import *
F = pd.read_parquet(D / "feat.parquet"); z_ = np.load(D.parents[2] / "round20/us_fundamentals/data/evt2.npz", allow_pickle=True); nm = z_["names"].astype(str); keep = [i for i, n in enumerate(nm) if n[0] in "fgv"]; J = np.load(D / "pan.npz")["J"]; ix = {int(j): q for q, j in enumerate(J)}
j = z_["j"]; m = np.isin(j, J); X = pd.DataFrame(z_["X"][m][:, keep], columns=[f"r_{nm[i]}" for i in keep]).astype("f4"); X["q"] = [ix[int(v)] for v in j[m]]; X["a"] = z_["a"][m].astype("i8"); X = X.sort_values("a")
F["e"] = (F.rd - 2).astype("i8"); F["q"] = F.q.astype("i8"); X["q"] = X.q.astype("i8"); F = pd.merge_asof(F.sort_values("e"), X, left_on="e", right_on="a", by="q", tolerance=150).sort_values(["q", "rd"]).reset_index(drop=True); F["r_age"] = F.e - F.a
print(len(F), "with a report", F.a.notna().mean()); F.drop(columns=["a"]).to_parquet(D / "feat2.parquet")
