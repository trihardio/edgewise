"""Daily open, close, adjusted close of the Taiwanese stocks round 20 did not fetch: Yahoo first, FinMind (dead companies included) for the rest. data/px/<code>.parquet"""
import json,time,sys,urllib.request,urllib.error,pathlib,pandas as pd,numpy as np
H=pathlib.Path(__file__).resolve().parent; O=H/'data/px'; O.mkdir(parents=True,exist_ok=True); n=pd.read_csv(H/'data/need_px.csv',dtype={'code':str}).sort_values('m',ascending=False).drop_duplicates('code')
def get(u):
    for k in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'paper-research-reader'}),timeout=40))
        except urllib.error.HTTPError as e:
            if e.code in(404,400,422): return None
            if e.code==402: print('finmind hour limit',time.strftime('%H:%M'),flush=True); time.sleep(600); continue
            time.sleep(15*(k+1))
        except Exception: time.sleep(10)
ok=0
for c,b in zip(n.code,n.b):
    f=O/f'{c}.parquet'
    if f.exists(): continue
    x=None
    for suf in(('.TW','.TWO') if b=='sii' else('.TWO','.TW')):
        j=get(f'https://query1.finance.yahoo.com/v8/finance/chart/{c}{suf}?period1=1325376000&period2={int(time.time())}&interval=1d'); time.sleep(1.1)
        r=((j or {}).get('chart',{}).get('result') or [None])[0]
        if r and r.get('timestamp') and len(r['timestamp'])>50:
            q=r['indicators']['quote'][0]; x=pd.DataFrame(dict(c=q['close'],o=q['open'],a=r['indicators']['adjclose'][0]['adjclose']),pd.to_datetime(np.array(r['timestamp'])+28800,unit='s').normalize()).dropna(); break
    if x is not None: x.to_parquet(f); ok+=1
    else: open(H/'data/px_none.txt','a').write(c+'\n')
print('done',ok,flush=True)
