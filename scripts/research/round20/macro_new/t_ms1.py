import numpy as np, pandas as pd, base as B, net
ev = pd.read_parquet(net.D / "events.parquet"); ev = ev[ev.kind.notna() & ev.s.notna()]; ev["day"] = pd.to_datetime(ev.date.astype(str))
MK = ["US2", "US10", "BUND", "JGB", "SP500", "RUSSELL", "EUROSTX", "GOLD", "SILVER", "COPPER", "CRUDE_W", "GAS_US", "SOYBEAN", "CORN", "COFFEE", "EUR", "JPY", "AUD", "MXP"]
b = B.book(MK, "2016"); idx = b.z.index
def S(reg, kind, hl):
    e = ev[ev.reg.isin(reg) & ev.kind.isin(kind)]; p = e.groupby("day").s.sum(); i = idx.searchsorted(p.index); p = p[i < len(idx)]; p.index = idx[i[i < len(idx)]]; x = p.groupby(level=0).sum().reindex(idx).fillna(0).ewm(halflife=hl, adjust=False).mean()
    return (x / x.expanding(120).std().shift(1)).clip(-2, 2)
R = dict(US=["US"], EA=["EA", "DE", "FR", "IT"], CN=["CN"], WORLD=None)
rows = []
for rn, reg in R.items():
    for kn, k in dict(growth=["growth"], infl=["infl"], jobs=["jobs"], gj=["growth", "jobs"]).items():
        if rn == "CN" and kn == "jobs": continue
        for hl in (2, 10, 40):
            f = S(reg or list(ev.reg.unique()), k, hl); y = B.single(b, pd.DataFrame({c: f for c in MK})); s = y["2017-06":].apply(B.sr).round(2); rows.append([rn, kn, hl, *s.tolist()])
o = pd.DataFrame(rows, columns=["reg", "kind", "hl", *MK]); o.columns = [c[:5] for c in o.columns]; print(o.to_string(index=False))
