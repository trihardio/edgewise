import sys,re,ast; sys.argv=['x','0']; sys.path.insert(0,'scripts/research/round21/review_coin_calendar')
from stress import *
k=set(zip(L.t,L.title)); print('dropped',[(str(r.utc)[:13],r.cs,round(r.age),r.net168,r.title[:50]) for r in b.itertuples() if (r.utc,r.title) not in k])
ev=prep(L); M=grid(ev); r,ch=roll(M); print('my picks',{y:c for y,c in ch.items()})
nm={'any':'any','age 30+':'30','age 60+':'60','not down 10% in 24 h':'nd','majors':'be','alts':'alt','none':'none'}
t=open(R+'../coin_calendar/data/swap4.log').read(); m=re.search(r'picks (\{.*\})',t); pk=ast.literal_eval(m[1]) if m else None
print('lab first picks',pk)
lg=pd.read_csv(R+'../coin_calendar/returns_reopen_fade.csv',index_col=0,parse_dates=True).ret
# additive version: daily pnl over entry equity, as the lab books it
def add(g):
    x=np.zeros(n+1);u=np.zeros(n+1)
    for v in ev:
        f,hold,hd,sz=g
        if f=='30' and v['age']<30 or f=='60' and v['age']<60 or f=='nd' and v['x']<-.10: continue
        a,q=sim([v],'any',hold,hd,sz)
        if not len(q): continue
        w=min(q.w.iloc[0],max(0,1-u[v['h']]))
        if w<=0: continue
        s=(a+1).cumprod(); d=s.diff().fillna(0).values/q.w.iloc[0]*w; x[:len(d)]+=d; u[v['h']:v['h']+hold]+=w
    return pd.Series(x[:len(ix)//24],index=M.index)
A=pd.DataFrame({g:add(g) for g in G}); ra,ca=roll(A); print('lab booking',stats(ra),yrs(ra),'corr',round(ra.corr(lg),3)); print('same picks?',{y:len(set(ca[y])&set(ch[y])) for y in ch})
rb,_=roll(M,pick=ca); print('my booking, those picks',stats(rb),yrs(rb))
