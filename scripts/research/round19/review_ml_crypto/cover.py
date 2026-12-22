from panel import *
prem, spot = al(rd("prem","data/")), al(rd("sqv"))
print("last traded day before panel end (dead):", int((C.iloc[-1].isna()).sum()), "coins", C.shape)
f14 = (O.shift(-15)/O.shift(-1)-1)
print("RET extremes", np.nanmax(RET), np.nanmin(RET), "zero-ret share", float((RET==0).sum().sum()/RET.notna().sum().sum()))
for nm, x in (("prem", prem), ("spot", spot)):
    for lo, hi in ((1,100),(101,200),(201,300)):
        m = (RANK>=lo)&(RANK<=hi)&(days>=pd.Timestamp("2020-09-01",tz="UTC"))[:,None]
        h = x.notna()
        r = lambda s: float(np.nanmean(f14.where(s).to_numpy()))
        print(nm, lo, hi, "coverage %.3f"%(float((h&m).sum().sum()/m.sum().sum())), "fwd14 has %.4f  lacks %.4f"%(r(m&h), r(m&~h)))
    cov=(x.notna()&OK).sum(axis=1)/OK.sum(axis=1); print(nm, cov.groupby(cov.index.year).mean().round(3).to_dict())
print("n eligible", OK.sum(axis=1).groupby(days.year).mean().round(0).to_dict())
