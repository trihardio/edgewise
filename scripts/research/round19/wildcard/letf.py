"""Names with 2x single-stock ETFs: does a big day reverse overnight, now (2024-26) against before those funds (2015-21)?"""
import numpy as np, pandas as pd, yh
U = "TSLA NVDA MSTR COIN AMD PLTR SMCI AAPL AMZN META MSFT GOOGL NFLX BABA HOOD IONQ RGTI QBTS OKLO RKLB SOFI HIMS UPST AFRM MARA RIOT CLSK AVGO MU TSM INTC ARM CRWV CRCL SOUN BBAI LLY PANW CRWD SNOW SHOP UBER RBLX DKNG GME CVNA APP RDDT ASTS TEM NBIS".split()
fr = []
for s in U + ["KO", "PG", "JNJ", "XOM", "CAT", "HD", "PEP", "CSCO", "ORCL", "QCOM", "TXN", "ADBE", "CRM", "DIS", "BA", "GE", "F", "GM", "T", "WFC", "PFE", "MRNA", "ROKU", "ETSY", "DDOG", "ZS", "OKTA", "TWLO", "LYFT", "PINS", "SNAP", "CCL", "AAL", "UAL", "FCX", "CLF", "X", "NUE", "DVN", "OXY"]:
    d = yh.get(s, "us")
    if d is None: continue
    d = d[d.index >= "2015-01-01"]; r = d.adj.pct_change(); on = (d.open.shift(-1) * d.adj.shift(-1) / d.close.shift(-1)) / d.adj - 1; day = d.close.shift(-1) / d.open.shift(-1) - 1
    fr.append(pd.DataFrame(dict(s=s, L=s in U, r=r, sd=r.rolling(60).std().shift(1), on=on, day=day, nx=d.adj.shift(-5) / d.adj - 1)))
x = pd.concat(fr).dropna(); x["z"] = x.r / x.sd; x["era"] = pd.cut(x.index.year, [2014, 2019, 2021, 2023, 2024, 2025, 2026], labels=["15-19", "20-21", "22-23", "24", "25", "26"]); x["fade"] = -np.sign(x.r)
for c in ("on", "day", "nx"): x["f_" + c] = x[c] * x.fade * 100
for nm, k in (("|r|>4%", x.r.abs() > .04), ("|z|>2", x.z.abs() > 2), ("up>6%", x.r > .06), ("down<-6%", x.r < -.06)):
    g = x[k].groupby(["L", "era"], observed=True); print(nm); print(pd.concat([g.f_on.mean(), g.f_on.sem().rename("se"), g.f_day.mean(), g.f_nx.mean(), g.size().rename("n")], axis=1).round(2).T.to_string())
