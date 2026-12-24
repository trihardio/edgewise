from panel import *
P = load(); m = meta(); O, C, Q, F, H, L, N = (P[k] for k in ("o","c","qv","fund","h","l","n"))
print(O.shape, O.index[0], O.index[-1]); print(m.underlyingType.value_counts().to_dict(), m.status.value_counts().to_dict(), m.quoteAsset.value_counts().to_dict())
on = pd.to_datetime(m.onboardDate, unit="ms"); print(on.dt.to_period("M").astype(str).value_counts().sort_index().to_dict())
print("in meta not on disk", [s for s in m.index if s not in O.columns][:20], "last bar early:", {s: str(O[s].last_valid_index()) for s in O if O[s].last_valid_index() < O.index[-1]})
mo = O.index.tz_localize(None).to_period("M")
liq = Q.rolling(96).sum()/4 >= 5e5
for p in mo.unique():
    k = mo == p; v = O[k].notna() & liq[k]
    print(p, "names", int(v.any().sum()), "bars", int(v.sum().sum()), "flat% ", round(100*((H[k]==L[k]) & v).sum().sum()/max(1,v.sum().sum()),2), "zeroqv%", round(100*((Q[k]==0)&v).sum().sum()/max(1,v.sum().sum()),2), "o!=prevc>1%", int((((O[k]/C.shift()[k]-1).abs()>.01)&v).sum().sum()), "bar>15%", int((((C[k]/O[k]-1).abs()>.15)&v).sum().sum()), "gaps", int((O[k].isna() & O.ffill()[k].notna()).sum().sum()))
fh = F.where(F!=0).notna().groupby(F.index.hour).sum().sum(axis=1); print("funding stamps by hour", fh.to_dict())
