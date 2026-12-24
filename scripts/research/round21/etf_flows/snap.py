"""Snapback after the forced trade: need = last night's fund money x (L^2-L) x today's move, top tenth of the past year -> opposite side. Entry at the close or next open, exit next close. Net of 10 bp a round trip."""
from roll import *
C = pd.read_parquet(D / "real_close.parquet").reindex(IX); Oa = pd.read_parquet(D / "real_open.parquet").reindex(IX); stk = SEC + IDX + CTY
def f(x): x = x.dropna(); return f"{x.mean()*1e4:5.0f}bp t{x.mean()/x.std()*len(x)**.5:4.1f} n{len(x)}" if len(x) > 20 else "-"
r = C[U].pct_change(fill_method=None); need = P["reb"].shift(1)[U] * r; qn = need.abs().rolling(250, min_periods=100).rank(pct=True); qr = r.abs().rolling(250, min_periods=100).rank(pct=True); g = -np.sign(r)
for nm, fw in (("close>close", C[U].shift(-1) / C[U] - 1), ("open>close", C[U].shift(-1) / Oa[U].shift(-1) - 1)):
    y = g * fw - 1e-3
    for lab, m in (("need", qn > .9), ("move only", qr > .9), ("need, not move", (qn > .9) & (qr <= .9))):
        for grp, c in (("stock", stk), ("sector", SEC), ("other", [u for u in U if u not in stk]), ("SEM", ["SEM"]), ("FIN", ["FIN"])):
            z = y[c].where(m[c]); d = z.mean(axis=1); up, dn = z.where(r[c] > 0).mean(axis=1), z.where(r[c] < 0).mean(axis=1); print(f"{nm} {lab:15}{grp:7} 08-16", f(d["2008":"2016"]), "| 17-26", f(d["2017":]), "| short after up", f(up["2017":]), "| buy after down", f(dn["2017":]))
