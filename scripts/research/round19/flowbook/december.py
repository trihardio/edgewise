"""One read of 2026-12-01..21 for the frozen v2 book, the live book and trend. 21 days cannot prove anything; they can embarrass."""
from core import *; from v2 import *
class PX(Panel):
    def __init__(self):
        super().__init__(); D=pd.read_parquet(HERE/'data/dec_bars.parquet'); D.index=D.index.set_levels([f'binance:{s}' for s in D.index.levels[0]],level=0)
        ix=self.idx.append(pd.date_range('2026-12-01','2026-12-21',tz='UTC'))
        for a,b in (('o','open'),('h','high'),('l','low'),('c','close'),('qv','qv'),('taker','taker')):
            x=D[b].unstack(0).reindex(columns=self.cols); setattr(self,a,pd.concat([getattr(self,a),x]).reindex(ix))
        f=pd.read_parquet(HERE/'data/dec_fund.parquet')['f'].reset_index(); f['sym']='binance:'+f['sym']; t=f['t'].dt.round('min')
        fd=f.assign(d=t.dt.floor('D')).groupby(['d','sym'])['f'].sum().unstack().reindex(columns=self.cols); fp=f.assign(d=(t-pd.Timedelta(minutes=1)).dt.floor('D')).groupby(['d','sym'])['f'].sum().unstack().reindex(columns=self.cols)
        self.fund=pd.concat([self.fund,fd[fd.index>='2026-12-01']]).reindex(ix); self.fp=pd.concat([self.fp,fp[fp.index>='2026-12-01']]).reindex(ix).fillna(0)
        self.idx=ix; self.ret=(self.o.shift(-1)/self.o-1).fillna(self.c/self.o-1); self.net=self.ret.fillna(0)-self.fp
        self.med=self.qv.rolling(30,min_periods=15).median(); self.age=self.c.notna().cumsum().where(self.c.notna()); self.vol=self.c.pct_change(fill_method=None).rolling(30,min_periods=20).std(); self.rank=self.med.rank(axis=1,ascending=False)
        m=pd.read_parquet(HERE/'data/dec_metrics.parquet'); m['k']='binance:'+m['sym']; m['d']=pd.to_datetime(m['d'],utc=True); self.m=m.set_index(['d','k'])
    def fact(self,k):
        if k in('oi_last','oiv_last','ls_mean','tta_mean'):
            a=pd.read_parquet(R18/f'cache/facts_full/{k}.parquet'); x=self.m[k].unstack(); return pd.concat([a[a.index<'2026-11-01'],x]).reindex(index=self.idx,columns=self.cols).astype(float)
        raise KeyError(k)
if __name__=='__main__':
    P=PX(); print('sf check: day taker x volume equals hourly sum', float(((2*P.taker-1)*P.qv).loc['2026-05-05'].sub(Panel.fact(P,'sf').loc['2026-05-05']).abs().max()/P.qv.loc['2026-05-05'].max()))
    m=lambda x,n:x.rolling(n,min_periods=max(1,int(n*.7))).mean(); s=lambda x,n:x.rolling(n,min_periods=int(n*.8)).sum(); sf=(2*P.taker-1)*P.qv; oi,oiv,ls,ta=(P.fact(k) for k in('oi_last','oiv_last','ls_mean','tta_mean'))
    F={f'tk{n}':m(P.taker,n) for n in(1,3,7,14,28)}|{f'fu{n}':m(P.fund,n) for n in(1,3,7,14)}|{'flow_oi7':s(sf,7)/m(oiv,7),'flow_oi28':s(sf,28)/m(oiv,28),'ls7':m(ls,7),'ls_chg':ls/m(ls,30),'oi7':oi/oi.shift(7),'oi30':oi/oi.shift(30),'tta7':m(ta,7)}
    G=Sig.__new__(Sig); G.P,G.R,G.c=P,{k:v.to_numpy(np.float32) for k,v in F.items()},{}
    T,Q=book_v2(P,G),trend(P); old=pd.read_parquet(HERE/'data/T_v2.parquet'); print('gap to saved weights 2026-10-15',float((T.loc['2026-10-15']-old.loc['2026-10-15']).abs().max()))
    A=band(P,vol_target(P,T+Q),.002); held=A.loc['2026-12-01':].abs().max(); gone=[k for k in held[held>1e-4].index if P.c.loc['2026-12-21',k]!=P.c.loc['2026-12-21',k]]; print('held but no December bars',gone)
    for nm,X in(('v2 final',A),('v2 book alone',T),('trend alone',Q),('live book',base(P))):
        x=pnl(P,X)['2026-12-01':]; print(f"{nm:14} Dec 1-21: {((1+x).prod()-1)*100:+.2f}%  worst day {x.min()*100:.2f}%  days up {(x>0).sum()}/{len(x)}")
    pnl(P,A)['2022':].rename('ret').rename_axis('date').to_csv(HERE/'out/v2_final_to_dec21.csv')
