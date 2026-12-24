"""US companies that report every month (fund managers' assets, brokers, exchanges, Progressive, airlines, truckers, chains, card trusts, mortgage REITs) through 8-K notices. A company counts only while its own past year shows the habit.
fetch: SEC submissions + Yahoo daily. test: return after the notice by the first day's reaction, and the days before the next expected notice."""
import json,sys,time,subprocess,pathlib,numpy as np,pandas as pd
H=pathlib.Path(__file__).resolve().parent; O=H/'data/us'; O.mkdir(exist_ok=True)
TK='BEN TROW IVZ AB VCTR CNS APAM VRTS WT FHI AMG JHG SEIC SCHW IBKR LPLA RJF HOOD MKTX TW VIRT CME ICE NDAQ CBOE PGR ALL KMPR UVE TRV DAL LUV UAL AAL ALK JBLU ALGT SKYW ODFL SAIA XPO ARCB WERN KNX JBHT COST BKE CATO TGT GAP ANF ROST TJX M KSS BURL AEO URBN WMT COF SYF BFH AXP JPM C BAC WFC AGNC ARR DX ORC TWO NLY O MAIN GAIN GLAD PSEC GM F TSLA WGO THO MGM LVS WYNN MCD SBUX CMG DRI DPZ CVS HD LOW NUE STLD RHI MAN HOG PII EWBC OZK MS GS BLK STT BK NTRS PFG LNC VOYA HLI AVB EQR CPT MAA UDR ESS INVH AMH SPG'.split()
def j(u):
    for k in range(4):
        r=subprocess.run(['curl','-s','-m','60','--compressed','-A','paper-research-reader',u],capture_output=True).stdout
        try: return json.loads(r)
        except Exception: time.sleep(10*(k+1))
if sys.argv[1]=='fetch':
    cik=json.load(open(H.parents[1]/'round19/rescue_stocks/data/cik.json')); rows=[]; miss=[]
    for s in TK+['SPY']:
        f=O/f'{s}.parquet'
        if not f.exists():
            y=j(f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=1072915200&period2={int(time.time())}&interval=1d'); time.sleep(1); r=(y or {}).get('chart',{}).get('result')
            if r and r[0]['indicators']['quote'][0].get('open'): r=r[0]; q=r['indicators']['quote'][0]; pd.DataFrame(dict(o=q['open'],c=q['close'],a=r['indicators']['adjclose'][0]['adjclose'],v=q['volume']),pd.to_datetime(np.array(r['timestamp']),unit='s').tz_localize('UTC').tz_convert('America/New_York').normalize().tz_localize(None)).dropna().to_parquet(f)
        c=cik.get(s)
        if c is None: miss.append(s); continue
        x=j(f'https://data.sec.gov/submissions/CIK{int(c):010d}.json'); time.sleep(.5)
        if not x: miss.append(s); continue
        P=[x['filings']['recent']]+[j('https://data.sec.gov/submissions/'+g['name']) for g in x['filings']['files'] if g['filingTo']>='2004-06-01']; time.sleep(.5)
        for p in P:
            if p: rows+=[(s,i,a) for f2,i,a in zip(p['form'],p['items'],p['acceptanceDateTime']) if f2=='8-K']
    pd.DataFrame(rows,columns=['sym','items','acc']).to_parquet(O/'_8k.parquet'); print('8-Ks',len(rows),'no cik',miss); sys.argv[1]='test'
if sys.argv[1]=='test':
    E=pd.read_parquet(O/'_8k.parquet'); E['t']=pd.to_datetime(E.acc,utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None); E=E[E['items'].str.contains('7.01|8.01|2.02',regex=True)].sort_values('t'); spy=pd.read_parquet(O/'SPY.parquet'); days=spy.index; out=[]
    sa=spy.a.values; so=(spy.o*spy.a/spy.c).values
    for s,g in E.groupby('sym'):
        f=O/f'{s}.parquet'
        if not f.exists(): continue
        p=pd.read_parquet(f); p=p[~p.index.duplicated()].reindex(days); A=p.a.values; OP=(p.o*p.a/p.c).values
        d=g.t.dt.normalize(); dom=g.t.dt.day.values; ym=(g.t.dt.year*12+g.t.dt.month).values; ord_=g.t.values
        for k in range(len(g)):
            prev=(ym<ym[k])&(ym>=ym[k]-12); near=np.unique(ym[prev&(np.abs(dom-dom[k])<=3)]).size
            if near<9: continue
            after=g.t.iloc[k].hour*60+g.t.iloc[k].minute>=9*60+25; i0=days.searchsorted(d.iloc[k],side='right' if after and g.t.iloc[k].hour>=16 else 'left')   # reaction day
            if i0<30 or i0>=len(days)-25 or not np.isfinite(A[i0-21:i0+22]).all(): continue
            ex=lambda a,b:A[b]/A[a]-sa[b]/sa[a]; sd=np.std(np.diff(np.log(A[i0-21:i0]))-np.diff(np.log(sa[i0-21:i0]))); fo=lambda n:A[i0+n]/OP[i0+1]-sa[i0+n]/so[i0+1]
            out.append((s,days[i0],ex(i0-1,i0)/sd,ex(i0-1,i0),ex(i0-6,i0-1),fo(3),fo(10),fo(20),'2.02' in g['items'].iloc[k]))
    x=pd.DataFrame(out,columns=['s','d','z','r0','pre5','f3','f10','f20','earn']).drop_duplicates(['s','d']); x.to_parquet(O/'_ev.parquet'); print('events',len(x),'names',x.s.nunique(),'by year',x.d.dt.year.value_counts().sort_index().to_dict())
    x['q']=pd.cut(x.z,[-99,-2,-1,-.3,.3,1,2,99]); 
    for nm,y in(('all',x),('not earnings',x[~x.earn]),('to 2015',x[x.d<'2016']),('2016 on',x[x.d>='2016'])): print(nm); print((y.groupby('q',observed=True)[['r0','f3','f10','f20']].mean()*100).round(2).assign(n=y.groupby('q',observed=True).size(),t10=y.groupby('q',observed=True).f10.apply(lambda v:v.mean()/v.std()*len(v)**.5).round(1)).to_string())
    print('five days before the notice, %',round(x.pre5.mean()*100,3),'t',round(x.pre5.mean()/x.pre5.std()*len(x)**.5,1),'day itself',round(x.r0.mean()*100,3),'t',round(x.r0.mean()/x.r0.std()*len(x)**.5,1))
