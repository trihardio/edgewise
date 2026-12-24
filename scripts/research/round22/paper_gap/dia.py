import env, pandas as pd, numpy as np
f = pd.read_parquet(env.HERE/"data/funding.parquet"); d = f[f.sym=="DIAUSDT"].copy(); d["at"]=pd.to_datetime(d.t,unit="ms").dt.strftime("%d %H:%M")
print(d.tail(20)[["at","rate","mark"]].to_string(index=False))
B="https://fapi.binance.com/fapi/v1"
r=env.get(f"{B}/klines",symbol="DIAUSDT",interval="1h",startTime=1797897600000,endTime=1798095599999,limit=100)
for q in r[-34:]: print(pd.to_datetime(q[0],unit="ms").strftime("%d %H"),q[1],q[2],q[3],q[4],round(float(q[7])/1e6,1), end=" | ")
