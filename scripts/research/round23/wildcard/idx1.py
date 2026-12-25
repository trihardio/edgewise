"""Seven stock indexes (CFD minutes 2010 to 2025): do leveraged funds and option hedgers push the last half hour in the direction of the day, and does the night give it back?"""
from fxlib import *; import gc
Z=dict(jpxjpy=('Asia/Tokyo','15:00','09:00'),grxeur=('Europe/Berlin','17:30','09:00'),ukxgbp=('Europe/London','16:30','08:00'),hkxhkd=('Asia/Hong_Kong','16:00','09:30'),auxaud=('Australia/Sydney','16:00','10:00'),frxeur=('Europe/Paris','17:30','09:00'),etxeur=('Europe/Berlin','17:30','09:00'),spxusd=('America/New_York','16:00','09:30'))
f=lambda v:'%+5.1f/%+4.1f'%st(v)[:2]+'(%d)'%st(v)[2]
def add(t,m): a=int(t[:2])*60+int(t[3:])+m; return '%02d:%02d'%(a//60,a%60)
for p,(z,cl,op) in Z.items():
    if not (H/f'data/h_{p}.parquet').exists(): continue
    c=p.upper(); h=hist(p); C=Clock(h[[c+'_o']]); D=pd.bdate_range(max(h.index[0],pd.Timestamp('2010-06-01')).normalize(),h.index[-1].normalize())
    def g(t,s=0):
        x=C.at(z,D,t,s)[c]
        if p=='jpxjpy' and t in ('14:00','14:30','15:00','15:10'): 
            y=C.at(z,D,add(t,30),s)[c]; x=x.where(D<'2024-11-05',y)
        return x
    ca=g(add(cl,-1)); a=g(add(cl,-30)); a1=g(add(cl,-60)); o=g(op); o30=g(add(op,30)); pc=ca.shift(1); r=a-pc; L=ca-a; on=o30.shift(-1)-ca; id_=ca-o30
    n=r.notna().sum(); print(p,D[0].date(),D[-1].date(),'days',n,'| corr rest-of-day with last 30m %.3f'%r.corr(L),'night %.3f'%(ca-pc).corr(on))
    s=np.sign(r)
    for th in (0,.01,.02): 
        k=r.abs()>th; print('   move >',th,'last 30m',f((s*L)[k]),'2010-17',f((s*L)[k&(D.year<2018)]),'2018-25',f((s*L)[k&(D.year>=2018)]),'| night reversal',f(-(np.sign(ca-pc)*on)[k]),'2018-25',f(-(np.sign(ca-pc)*on)[k&(D.year>=2018)]))
    print('   drift: night',f(on),'day',f(id_),'2018-25 night',f(on[D.year>=2018]),'day',f(id_[D.year>=2018]))
    del C,h; gc.collect()
