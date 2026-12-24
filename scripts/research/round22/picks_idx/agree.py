"""When do the scores agree, and is the chance really better then? Every liquid stock-day of 2013 to 2026, by how many of six scores put it in the day's best 5%, and by market state."""
from grid2 import *
k = YR >= 2013; f = {h: M[f"f{h}"][k] for h in HS}; L = M["liq"][k]; names = ["n", "v", "ret", "top", "rank", "up"]; ag = sum((nz(SC[q][k] if q != "v" else M["v"][k]) >= .95).astype(int) for q in names); ag[~L] = -1; day = np.repeat(np.arange(k.sum())[:, None], N, 1); mo = MO[k][:, None] * np.ones((1, N), int); rnd = {h: np.nanmean(np.where(L, f[h], np.nan), 1)[:, None] for h in HS}
def cell(m, h=20):
    x = f[h][m]; g = np.isfinite(x); d = (f[h] - rnd[h])[m][g]; x = x[g]; u = pd.Series(x).groupby(mo[m][g]).mean(); j = np.broadcast_to(np.arange(N), m.shape)[m][g]; ep = len(set(zip(j, mo[m][g]))); return dict(n=len(x), days=len(np.unique(day[m][g])), stock_months=ep, up=100 * (x > 0).mean(), mean=100 * x.mean(), med=100 * np.median(x), win=100 * x[x > 0].mean(), loss=100 * x[x <= 0].mean(), over_random=100 * d.mean(), t=u.mean() / u.std() * len(u) ** .5) if len(x) > 50 else {}
pd.set_option("display.width", 200); br = M["breadth"][k][:, None]; reg = M["regime"][k][:, None]; rows = []
for a in range(7): rows.append(dict(g=f"{a} of 6", **cell(ag == a)))
for nm, c in (("breadth<30%", br < .3), ("30-40%", (br >= .3) & (br < .4)), ("40-50%", (br >= .4) & (br < .5)), ("50-60%", (br >= .5) & (br < .6)), (">60%", br >= .6), ("bull", reg > 0), ("neutral", reg == 0), ("bear", reg < 0)):
    rows += [dict(g=f"4+ of 6, {nm}", **cell((ag >= 4) & c)), dict(g=f"0 of 6, {nm}", **cell((ag == 0) & c))]
for nm, c in (("no bad report", ~M["badrep"][k]), ("bad report", M["badrep"][k]), ("on do-not-hold list", M["ban"][k]), ("over Rp 5 bn a day", nz(M["v20"][k]) >= 5e9), ("over Rp 20 bn", nz(M["v20"][k]) >= 2e10), ("calm (ATR low half)", M["atr"][k] < .02), ("wild", M["atr"][k] >= .035), ("also in the app's list", M["listed"][k]), ("not in the app's list", ~M["listed"][k]), ("fired", M["fired"][k])): rows.append(dict(g=f"4+ of 6, {nm}", **cell((ag >= 4) & c & L)))
print(pd.DataFrame(rows).round(1).to_string(index=False))
