import pandas as pd, json, urllib.request, urllib.error, time
s=pd.read_parquet("scripts/research/round22/crypto_new/data/gate_names.parquet"); d=s[(~s.in_panel)&(~s.file)&s.contract_type.isna()]
print(d.groupby(d.to.dt.year).size().to_dict(), d.groupby(d.since.dt.year).size().to_dict())
print(d[d.to>'2023-12-01'].coin.sample(60,random_state=1).tolist())
H={"User-Agent":"paper-research-reader"}
def g(q):
    try: return json.load(urllib.request.urlopen(urllib.request.Request("https://api.gateio.ws/api/v4/futures/usdt/"+q,headers=H),timeout=40))
    except urllib.error.HTTPError as e: return f"http {e.code} {e.read()[:120]}"
for c in d[d.to>'2024-03-01'].sample(5,random_state=2).coin:
    a=g(f"contract_stats?contract={c}_USDT&interval=1d&limit=2000"); b=g(f"candlesticks?contract={c}_USDT&interval=1d&limit=2000"); f=g(f"funding_rate?contract={c}_USDT&limit=1000")
    r=d[d.coin==c].iloc[0]
    print(c, r.since.date(), r.to, *(len(q) if isinstance(q,list) else q for q in (a,b,f)))
    if isinstance(b,list) and b: print("  ", b[0], b[-1], pd.to_datetime(b[-1]['t'],unit='s')); 
    if isinstance(f,list) and f: print("  ", pd.to_datetime(f[-1]['t'],unit='s'), f[0])
    time.sleep(.5)
