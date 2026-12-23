import duckdb, pandas as pd, numpy as np
R="scripts/research/"
print(duckdb.sql(f"select count(distinct sym), min(d), max(d), count(*) from '{R}round19/us_factory/data/yh.parquet'"), duckdb.sql(f"describe select * from '{R}round19/us_factory/data/yh.parquet'").df().column_name.tolist())
s="EWZ EWJ EWG EWU EWC EWA EWW EWH EWT EWY EWS EWM THD EIDO EPHE INDA TUR EZA EPOL EWI EWP EWQ EWN EWL EWD EWK EWO EIS ARGT ECH EPU GXG GREK MCHI FXI ASHR VNM KSA QAT UAE NORW EDEN EFNL ENZL NGE PAK EGPT SPY QQQ IWM GLD SLV USO UNG URA CORN WEAT SOYB LIT PPLT PALL CPER DBA TLT BTC".split()
print(duckdb.sql(f"select sym, min(d), max(d) from '{R}round19/us_factory/data/yh.parquet' where sym in ({','.join(repr(x) for x in s)}) group by sym order by sym").df().sym.tolist())
e=pd.read_parquet(R+"round19/macro/data/etf.parquet"); print(e.shape, e.index[0], e.index[-1], sorted({c.split('|')[1] for c in e.columns}), {c.split('|')[0] for c in e.columns})
c=pd.read_parquet(R+"round19/trend/data/cb_close.parquet"); print(c.shape,c.index[0],c.index[-1],list(c.columns)[:5]); print(pd.read_csv(R+"round19/idx52w/data/btc.csv").iloc[[0,-1]])
g=__import__("glob").glob(R+"round20/*/data/*etf*")+__import__("glob").glob("data/cache/AMEX*"); print(g[:30])
