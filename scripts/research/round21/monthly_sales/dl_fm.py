"""Raw daily prices of the 159 names Yahoo no longer has (nearly all left the boards): FinMind, no login, one request a name. data/pxfm/<code>.parquet (o, c, v raw)"""
import subprocess,json,time,pathlib,pandas as pd
H=pathlib.Path(__file__).resolve().parent; O=H/'data/pxfm'; O.mkdir(exist_ok=True)
for c in dict.fromkeys(open(H/'data/px_none.txt').read().split()):
    f=O/f'{c}.parquet'
    if f.exists(): continue
    for k in range(8):
        r=subprocess.run(['curl','-s','-m','60','-A','paper-research-reader',f'https://api.finmindtrade.com/api/v4/data?dataset=TaiwanStockPrice&data_id={c}&start_date=2012-01-01'],capture_output=True).stdout
        try: j=json.loads(r)
        except Exception: j={}
        if j.get('status')==200: break
        print(c,str(j.get('msg'))[:60],time.strftime('%H:%M'),flush=True); time.sleep(300 if j.get('status')==402 else 20)
    x=pd.DataFrame(j.get('data',[]))
    if len(x): x=pd.DataFrame(dict(o=x.open.values,c=x.close.values,v=x.Trading_money.values),pd.to_datetime(x.date.values)); x.to_parquet(f)
    time.sleep(2.5)
print('done',len(list(O.glob('*'))))
