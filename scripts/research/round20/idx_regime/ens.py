"""Learned switch: every January the states that worked best so far (after costs, over cash) vote on the share of money in the asset for the next year. Chain 2008 on (books: 2012 on)."""
from dial import *
F, Y, cash, idx = load(); S = pd.read_parquet(D / "states.parquet").astype(float); fam = pd.read_csv(D / "fam.csv", index_col=0).iloc[:, 0]; B = books(idx); X = F.X
four = B[["leaders", "neural", "trend", "rescue"]].mean(axis=1); un = pd.read_parquet(D / "gate1_10_ret.parquet")["none"].astype(float).reindex(idx)
T = {"IHSG": (X.pct_change().fillna(0), .006, "2003", 2008), "next100": (F.bs, .008, "2003", 2008), "ungated leaders": (un["2006":].fillna(0), .007, "2006", 2011), "book mix": (four["2008":].fillna(0), .007, "2008", 2012)}
NV = 0
def vote(asset, mode):
    global NV
    r, c, a0, y0 = T[asset]; Sx = S.loc[r.index]; ca = cash.loc[r.index]; Z = acct(Sx, r, ca, c); Z = Z.sub(ca, axis=0); w = pd.Series(np.nan, r.index); picks = {}; NV += 1
    for y in range(y0, 2027):
        z = Z.loc[a0:str(y - 1)]; ok = Sx.loc[a0:str(y - 1)].notna().sum() > max(600, .6 * len(z)); sh = (z.mean() / z.std() * 243 ** .5).where(ok).replace(np.inf, np.nan).dropna(); sh = sh[(Sx.loc[a0:str(y - 1), sh.index].mean().between(.1, .95))]
        o = sh.sort_values(ascending=False)
        if mode == "fam": p = list(o.groupby(fam.reindex(o.index), sort=False).head(1).index)
        elif mode == "fam3": p = list(o.groupby(fam.reindex(o.index), sort=False).head(3).index)
        else: p = list(o.index[:int(mode)])
        w.loc[str(y)] = Sx.loc[str(y), p].mean(axis=1); picks[y] = p
    return w[str(y0):], picks, y0
if __name__ == "__main__":
    for k, (r, c, a0, y0) in T.items():
        b = r[str(y0):]; ca = cash.loc[b.index]; print("==", line(k + " held", b), yrs(b)); print(line("cash", ca + 1e-9))
        for n, w in (("200-day", (X > X.rolling(200).mean()) * 1.), ("breadth 40%", (F.br50 > .4) * 1.), ("50/200", (X.rolling(50).mean() > X.rolling(200).mean()) * 1.), ("50/200 half", (X.rolling(50).mean() > X.rolling(200).mean()) * .5 + .5)): print(line(n, acct(w, r, cash.loc[r.index], c)[str(y0):], b))
        for mode in ("1", "5", "25", "100", "fam", "fam3"):
            w, p, _ = vote(k, mode); w2 = size(w, .3, .7, 0., .25); z = acct(w2.reindex(r.index).fillna(0), r, cash.loc[r.index], c)[str(y0):]; w3 = size(w, .3, .7, .5, .25); z3 = acct(w3.reindex(r.index).fillna(0), r, cash.loc[r.index], c)[str(y0):]
            print(line(f"vote {mode}", z, b), "avg", round(float(w2.mean()), 2)); print(line(f"vote {mode} floor half", z3, b))
            if mode in ("fam",): print("   ", yrs(z), "\n    picks 2026:", p[2026])
    print("votes tried", NV * 2)
