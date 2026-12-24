"""Without the books round 20's portfolio lab would not hold (size, shorts nobody could check, review says no): their money goes to the other books of the same place. Also writes the January 2027 units."""
from accounts import *
NO = ["flow1", "listing1", "kick", "prize", "etf", "drain", "paper", "phys", "macro", "tcarry", "volopt"]; rows, U = {}, {}
for nm in ACC:
    S, g = account(nm); c = money(S.columns, g); pl = PL[S.columns]; M = S * c; U[nm] = S.loc["2027-01-01"]; U[nm + ", % of money"] = 100 * M.loc["2027-01-01"]
    for tag, no in (("as it is", []), ("without doubtful books", NO), ("without doubtful books and Asia outside IDX", NO + ["myq", "sgq", "hkq", "twpub", "twmain", "twtpex"])):
        K = M.copy(); K[[n for n in no if n in K]] = 0.
        for p in ("cr", "id", "us"): k = pl[pl == p].index; b, a = K[k].sum(axis=1), M[k].sum(axis=1); K[k] = K[k].mul((a / b.where(b > 0)).fillna(0), axis=0)
        K = K.clip(upper=.35); s = green(run(R2, K / c, g), True); rows[f"{nm}, {tag}"] = {q: s[q] for q in ("yr", "sr", "dd", "day", "week", "month", "wd", "wm", "rm", "years")} | {"yr1": green(run(R1, K / c, g))["yr"]}
t = pd.DataFrame(rows).T; t.to_csv(H / "data/e20.csv"); print(t.map(lambda v: v if isinstance(v, str) else round(v, 1)).to_string())
u = pd.DataFrame(U).fillna(0); u[(u > 0).any(axis=1)].sort_values("greenest", ascending=False).round(4).rename_axis("book").to_csv(H / "units_2027.csv")
