"""When each Taiwanese company's monthly sales became readable: Anue (cnyes) prints one notice per company, stamped to the second (api.cnyes.com has no robots.txt;
news.cnyes.com allows all). One request at a time. data/cn/<yyyy-mm>.parquet (month of publication): t (UTC seconds), code, title. Only pages near sales notices are read whole."""
import json,time,sys,os,re,urllib.request,urllib.error,datetime as D,pathlib,pandas as pd
HERE=pathlib.Path(__file__).resolve().parent; O=HERE/'data/cn'; O.mkdir(parents=True,exist_ok=True); tz=D.timezone(D.timedelta(hours=8)); N=0; CUT=[]
REV=re.compile(r'月營收.*(年增|年減|億元|萬元)')
def q(s,e,p):
    global N; N+=1; u=f'https://api.cnyes.com/media/api/v1/newslist/category/announcement?startAt={s}&endAt={e}&limit=30&page={p}'
    for k in range(6):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'paper-research-reader'}),timeout=40))['items']; time.sleep(.2); return r
        except urllib.error.HTTPError as x:
            if x.code in(403,429): print('refused',x.code,flush=True); time.sleep(120*(k+1))
            else: time.sleep(5*(k+1))
        except Exception: time.sleep(5*(k+1))
    raise SystemExit('network down')
def scan(s,e,out,stride):   # the site rounds a window to whole days and stops at page 30: on days with over 900 notices the earliest hours are cut (n>30 is logged)
    i=q(s,e,1); n=i['last_page']; CUT.append(n>30)
    pg={1:i['data']}
    def get(p):
        if p not in pg: pg[p]=q(s,e,p)['data']
        return pg[p]
    isr=lambda p:any(REV.search(z['title']) for z in get(p))
    n=min(n,30)
    for p in sorted(set(list(range(1,n+1,stride))+[n]) if n else []):
        if isr(p):
            for d in(-1,1):
                k=p+d
                while 1<=k<=n and k not in pg and isr(k): k+=d
    for d in pg.values():
        for z in d: out[z['newsId']]=(z['publishAt'],(z.get('stock') or [''])[0],z['title'].strip()[:120])
def month(ym,stride=7):
    f=O/f'{ym}.parquet'
    if f.exists(): return
    a=D.datetime.fromisoformat(ym+'-01').replace(tzinfo=tz); out={}
    for d in range(1,12): s=int((a+D.timedelta(days=d)).timestamp()); scan(s,s+80000,out,stride)
    x=pd.DataFrame([(k,*v) for k,v in out.items()],columns=['id','t','code','title']); x['rev']=x.title.str.contains(REV.pattern.replace('(','(?:'),regex=True); x.to_parquet(O/'tmp.pq'); os.replace(O/'tmp.pq',f)
    print(ym,'items',len(x),'sales',x.rev.sum(),'codes',x[x.rev].code.nunique(),'cut days',sum(CUT[-11:]),'req',N,time.strftime('%H:%M'),flush=True)
if __name__=='__main__':
    ms=[str(p) for p in pd.period_range('2013-02','2026-12',freq='M')]; order=[]; 
    for k in range(8): order+=[m for i,m in enumerate(ms) if i%8==[0,4,2,6,1,5,3,7][k]]
    for m in order: month(m)
