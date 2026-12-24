"""P/E, yield and price to book of the second board on every signal day (www.tpex.org.tw, no robots.txt). One small file a month -> data/pe_otc.parquet"""
import json,time,subprocess,pathlib,pandas as pd
H=pathlib.Path(__file__).resolve().parent; px=pd.read_parquet(H.parents[1]/'round20/review_asia_stocks/data/px_otc.parquet',columns=['date','fm']); days=sorted(px.groupby('fm').date.min()); f=H/'data/pe_otc.parquet'
old=pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=['date']); have=set(old.date); L=[old] if len(old) else []
for d in days:
    if d in have: continue
    u=f'https://www.tpex.org.tw/www/zh-tw/afterTrading/peQryDate?date={d:%Y/%m/%d}&response=json'
    for k in range(5):
        try: j=json.loads(subprocess.run(['curl','-sf','-m','40','-A','paper-research-reader',u],capture_output=True,check=True).stdout); break
        except Exception as e: print(d.date(),repr(e)[:60],flush=True); time.sleep(8*(k+1)); j=None
    time.sleep(2)
    if not j or not j['tables'][0]['data']: print('none',d.date()); continue
    t=j['tables'][0]; x=pd.DataFrame(t['data'],columns=t['fields']); g=lambda n:pd.to_numeric(x[[c for c in x if n in c][0]].astype(str).str.replace(',',''),errors='coerce')
    L.append(pd.DataFrame(dict(date=d,code=x.iloc[:,0].str.strip(),pe=g('本益比'),dy=g('殖利率'),pb=g('淨值比'))))
z=pd.concat(L); z.to_parquet(f); g=z.groupby(z.date.dt.year); print(pd.DataFrame(dict(days=g.date.nunique(),rows=g.size(),pe_pos=g.pe.apply(lambda s:(s>0).mean().round(2)),med=g.pe.median())).to_string())
