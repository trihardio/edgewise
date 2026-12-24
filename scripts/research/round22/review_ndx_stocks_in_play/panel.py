"""Own daily panel: facts known before the open (day book) and at the close (night book). -> data/p.parquet"""
import duckdb, numpy as np, pandas as pd
from pathlib import Path
H=Path(__file__).resolve().parent; RS=H.parents[1]; D=H/'data'; D.mkdir(exist_ok=True)
Y=RS/'round19/us_factory/data/yh.parquet'; L=H.parent/'ndx_stocks_in_play/data'
z=np.load(RS/'round19/us_factory/data/panel.npz',allow_pickle=False)
m=pd.DataFrame({'sym':z['YS'].astype(str),'j':np.arange(len(z['YS']))}); m=m[m.sym!=''].drop_duplicates('sym')
c=duckdb.connect(); c.execute("set memory_limit='900MB'"); c.execute("set preserve_insertion_order=false"); c.execute(f"set temp_directory='{D}/tmp'")
W="over (partition by sym order by d rows between {} preceding and 1 preceding)"
f=lambda e,n,a='avg':f"{a}({e}) "+W.format(n)
c.execute(f"""create table a as select sym,j,d,o,h,l,c,v,row_number() over w n,lag(c) over w pc,lag(o) over w po,lag(h) over w ph,lag(l) over w pl,lag(v) over w pv,lag(c,2) over w pc2,lag(c,6) over w pc6,lag(c,21) over w pc21,
 lag(d) over w pd,lead(o) over w no,lead(d) over w nd from (select y.*,m.j from '{Y}' y join m using(sym) where d>='2008-12-01' and o>0 and c>0 and h>0 and l>0) window w as (partition by sym order by d)""")
c.execute("create table b as select *,greatest(h,pc)-least(l,pc) tr,ln(c/o) i,ln(o/pc) g from a")
q=f"""select sym,j,d,o,h,l,c,v,pc,no,nd,n,{f('c*v',20)} adv,{f('tr',14)}/pc atr,{f('i',5)} i5,{f('i',20)} i20,{f('i',60)} i60,{f('i',250)} i250,{f('g',5)} g5,{f('g',20)} g20,{f('g',60)} g60,{f('g',250)} g250,
 pv/nullif({f('v',20)},0) rv,(ph-pl)/pc2 rng,(pc-pl)/nullif(ph-pl,0) clv,pc/pc2-1 r1,pc/pc6-1 r5,pc/pc21-1 r20,pc/{f('h',252,'max')}-1 hh,pl/pc2-1 plow,pc/po-1 pday,sum((o=h and h=l and l=c)::int) {W.format(20)} flat,date_diff('day',pd,d) dd from b"""
c.execute(f"create table e as select * from ({q}) where n>30 and adv>=3e7 and flat<=2 and v>0 and atr>0 and dd<=6 and d>='2010-01-01'")
x=c.sql("select * from e order by d,sym").df(); x['d']=pd.to_datetime(x.d).astype('datetime64[us]')
s=c.sql(f"select d,o so,h sh,l sl,c sc from '{Y}' where sym='SPY' and d>='2009-06-01' order by d").df(); s['d']=pd.to_datetime(s.d).astype('datetime64[us]')
r=np.log(s.sc/s.sc.shift()); s['sg']=s.so/s.sc.shift()-1; s['sday']=s.sc/s.so-1; s['m20']=s.sc.shift()/s.sc.shift(21)-1; s['mv']=r.shift().rolling(20).std(); s['sno']=s.so.shift(-1); s['snd']=s.d.shift(-1)
x=x.merge(s.drop(columns=['sh','sl']),on='d',how='inner')
# price of that date: undo the later splits
sp=pd.read_parquet(L/'pairs.parquet',columns=['symbol','splits']); S={}
for a,b in zip(sp.symbol,sp.splits):
    if b is not None:
        k=[(np.datetime64(str(t['date'])[:10]),float(t['price_factor'])) for t in b if t.get('price_factor') and t.get('date')]
        if k: S[a]=k
fac=np.ones(len(x)); dv=x.d.values
for a,ix in x.groupby('sym').indices.items():
    for t,p in S.get(a,[]): fac[ix]*=np.where(dv[ix]<t,p,1.0)
x['raw']=x.pc/fac
# 8-K readable between the last close (16:00) and 09:27 today
cal=np.sort(s.d.values); K=pd.read_parquet(RS/'round20/us_text/data/k8.parquet',columns=['j','et','items']); K['et']=pd.to_datetime(K.et)
cut=cal+np.timedelta64(9*60+27,'m'); i=np.searchsorted(cut,K.et.values.astype('datetime64[us]'),side='left'); ok=(i>0)&(i<len(cal)); K=K[ok]; i=i[ok]; K['d']=cal[i]
prev=cal[i-1]+np.timedelta64(16*60,'m'); K=K[K.et.values>=prev]; K['er']=K['items'].fillna('').str.contains('2.02',regex=False)
k=K.groupby(['j','d']).agg(k8=('er','size'),er=('er','max')).reset_index(); k['d']=k.d.astype('datetime64[us]'); x=x.merge(k,on=['j','d'],how='left'); x['k8']=x.k8.fillna(0).clip(upper=3).astype('int8'); x['er']=x.er.eq(True).astype('int8')
nl=pd.read_csv(L/'nasdaqlisted.txt',sep='|'); x['nq']=x.sym.isin(set(nl.Symbol.astype(str)))
x['gap']=x.o/x.pc-1; x['oc']=x.c/x.o-1
last=x.groupby('sym').d.transform('max'); print('rows',len(x),'names',x.sym.nunique(),'nq',x[x.nq].sym.nunique(),'8k share',(x.k8>0).mean().round(3),'er',x.er.mean().round(4))
print(x[x.adv>=5e7].groupby(x.d.dt.year).agg(names=('sym','nunique'),nq=('nq','mean'),raw5=('raw',lambda t:(t<5).mean()),oc=('oc','std')).round(3).T.to_string())
for a in x.columns:
    if x[a].dtype=='float64': x[a]=x[a].astype('float32')
x.drop(columns=['n','flat','dd','snd']).to_parquet(D/'t.parquet',index=False); (D/'t.parquet').rename(D/'p.parquet')
