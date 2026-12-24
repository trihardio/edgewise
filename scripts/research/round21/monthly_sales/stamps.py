"""Which company each Anue sales notice belongs to: by code when printed, else by its three printed numbers (sales, yearly growth, year to date), else by name. -> data/stamps.parquet (pub month, code, t)"""
import re,pathlib,pandas as pd,numpy as np
H=pathlib.Path(__file__).resolve().parent; REV=H.parents[1]/'round20/review_asia_stocks'
R=pd.concat([pd.read_parquet(REV/f'data/rev_{b}.parquet',columns=['code','name','rev','yoy','ytd','period']) for b in('sii','otc')]).drop_duplicates(['period','code'])
R=R[R.period>='2012-12']; key=lambda r,y,z:(np.round(np.asarray(r,float),2)*100).round().astype('int64').astype(str)+np.array('_')+(np.round(np.abs(np.asarray(y,float)),2)*100).round().astype('int64').astype(str)
pat=re.compile(r'^(.+?)(\d{1,2})月營收([\d.,]+)(億|萬)元年(增|減)([\d.,]+)%'); out=[]; log=[]
R=R[np.isfinite(R.rev)&np.isfinite(R.yoy)]
for f in sorted((H/'data/cn').glob('20*.parquet')):
    x=pd.read_parquet(f); x=x[x.rev]; per=str(pd.Period(f.stem)-1); r=R[R.period==per]; 
    if not len(x): continue
    nm=dict(zip(r['name'].str.strip().str.replace('*',''),r.code)); codes=set(r.code); rn=dict(zip(r.code,r['name'])); by={}
    for c,v,y in zip(r.code,r.rev,r.yoy): by.setdefault((round(v/1e3),round(y*100)),[]).append(c)
    n=dict(code=0,num=0,name=0,none=0,wrongnum=0)
    for t,c,ti in zip(x.t,x.code,x.title):
        m=pat.match(ti)
        if not m or int(m[2])!=int(per[5:]): continue
        name=m[1].strip(); v=float(m[3].replace(',',''))/(1 if m[4]=='億' else 1e4); y=float(m[6].replace(',',''))*(1 if m[5]=='增' else -1); k=None; exact=False
        cand=[c2 for dv in(0,1,-1) for dy in(0,1,-1) for c2 in by.get((round(v*100)+dv,round(y*100)+dy),[])]; near=[z for z in set(cand) if set(rn[z])&set(name)]; cand=near or cand
        if c and c in codes: k=c; n['code']+=1; exact=c in cand
        elif len(set(cand))==1: k=cand[0]; n['num']+=1; exact=True
        else:
            q=[nm[z] for z in(name,name[:4],name[:3],name[:2]) if z in nm]
            if cand and any(z in cand for z in q): k=[z for z in q if z in cand][0]; exact=True; n['num']+=1
            elif name in nm: k=nm[name]; n['name']+=1
            else: n['none']+=1
        if k: out.append((f.stem,k,t,exact,v,y))
    log.append((f.stem,len(x),len(r),n['code'],n['num'],n['name'],n['none']))
S=pd.DataFrame(out,columns=['pub','code','t','exact','v','y']).sort_values('t'); S=S.drop_duplicates(['pub','code']); S.to_parquet(H/'data/stamps.parquet')
g=pd.DataFrame(log,columns=['pub','notices','companies','by_code','by_num','by_name','lost']); g['matched']=S.groupby('pub').size().reindex(g['pub']).values; g['exact']=S.groupby('pub').exact.mean().reindex(g['pub']).round(3).values
print(g.to_string(index=False)[:3500])
