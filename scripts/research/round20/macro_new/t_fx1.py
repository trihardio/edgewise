import numpy as np, pandas as pd, net, fxp, warnings; warnings.filterwarnings("ignore")
ev = pd.read_parquet(net.D / "events.parquet"); ev = ev[ev.kind.notna()]; ev["day"] = pd.to_datetime(ev.date.astype(str))
s = fxp.spot(); r = s.pct_change(fill_method=None)["2017":]; idx = r.index
REG = dict(EA="EUR", DE="EUR", FR="EUR", IT="EUR", GB="GBP", JP="JPY", AU="AUD", CA="CAD", CN="CNY", BR="BRL", ID="IDR", IN="INR", KR="KRW", MX="MXN", TR="TRY", ZA="ZAR", US="USD")
def S(kind=None, col="s", hl=10, reg=None):
    e = ev[ev[col].notna()]; e = e[e.kind.isin(kind)] if kind else e; e = e.assign(cur=e.reg.map(REG)); e = e[e.cur.notna()]
    p = e.pivot_table(index="day", columns="cur", values=col, aggfunc="sum"); i = idx.searchsorted(p.index); p = p[i < len(idx)]; p.index = idx[i[i < len(idx)]]; p = p.groupby(level=0).sum().reindex(idx).fillna(0)
    return p * 0 + p.ewm(halflife=hl, adjust=False).mean()
if __name__ == "__main__":
    C = ["EUR", "GBP", "JPY", "AUD", "CAD", "CNY", "BRL", "IDR", "INR", "KRW", "MXN", "TRY", "ZAR"]; G = ["EUR", "GBP", "JPY", "AUD", "CAD"]; E = [c for c in C if c not in G]
    out = []
    for kn, k in dict(all=None, growth=["growth"], infl=["infl"], jobs=["jobs"], trade=["trade"], rate=["rate"]).items():
        for col in ("s", "sp"):
            for hl in (1, 5, 20, 60, 130):
                x = S(k, col, hl); sd = x.expanding(120).std().shift(1); z = (x / sd).clip(-3, 3).reindex(columns=C + ["USD"]).fillna(0)
                ts = z[C].sub(z["USD"], axis=0); row = [kn, col, hl]
                for U in (C, G, E): row += [fxp.sr(fxp.run(ts[U], r[U])), fxp.sr(fxp.run(z[U].sub(z[U].mean(axis=1), axis=0), r[U]))]
                y = fxp.run(ts[C], r[C]); row += [fxp.sr(y[:"2021"]), fxp.sr(y["2022":])]; out.append(row)
    o = pd.DataFrame(out, columns="kind col hl tsAll xsAll tsG10 xsG10 tsEM xsEM ts17_21 ts22_26".split()).round(2); o.to_csv(net.D / "t_fx1.csv", index=False)
    print(o[o.col == "s"].drop(columns="col").to_string(index=False)); print(o[o.col == "sp"].groupby("kind")[["tsAll", "xsAll", "tsEM", "xsEM"]].mean().round(2).to_string())
