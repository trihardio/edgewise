"""Is 00:00 UTC a lucky hour? The same frozen book decided and traded at 04, 08, 12, 16 and 20 UTC, then split over three hours."""
from core import *; from v2 import *
import gc
sys.path[:0]=[str(HERE.parents[1]/'round16/p2_data'),str(HERE.parents[1]/'round16/p2_crypto')]; sys.dont_write_bytecode=True
import lib as _me
H1=HERE.parents[1]/'round16/p2_data/binance/1h'
import importlib.util as iu
sp=iu.spec_from_file_location('r16lib',HERE.parents[1]/'round16/p2_crypto/lib.py'); r16=iu.module_from_spec(sp); sp.loader.exec_module(r16)
class PO(Panel):
    def __init__(self,off):
        super().__init__(); O={k:{} for k in('o','h','l','c','qv','tb','fund','fp')}; sh=pd.Timedelta(hours=off)
        first,last=self.c.apply(pd.Series.first_valid_index),self.c.apply(pd.Series.last_valid_index); used=set(np.array(self.cols)[(self.rank<=160).any().to_numpy()])
        for k in self.cols:
            if k not in used: continue
            d=pd.read_parquet(H1/f"{k.split(':')[1]}.parquet",columns=['open','high','low','close','quote_volume','taker']); d=d[(d.index>=first[k])&(d.index<last[k]+pd.Timedelta(days=1))]
            q=(d.index-sh).floor('D'); gr=d.groupby(q); O['o'][k],O['h'][k],O['l'][k],O['c'][k],O['qv'][k]=gr.open.first(),gr.high.max(),gr.low.min(),gr.close.last(),gr.quote_volume.sum(); O['tb'][k]=(d.taker*d.quote_volume).groupby(q).sum(min_count=1)
            f=r16.funding('binance',k.split(':')[1])
            if f is not None and len(f):
                i=pd.DatetimeIndex(f.index); i=(i.tz_localize('UTC') if i.tz is None else i).round('min')-sh; v=f.to_numpy(float); a,b=i.floor('D'),(i-pd.Timedelta(minutes=1)).floor('D'); O['fund'][k],O['fp'][k]=pd.Series(v,a).groupby(level=0).sum(),pd.Series(v,b).groupby(level=0).sum()
        F={k:pd.DataFrame(v).reindex(index=self.idx,columns=self.cols).astype(float) for k,v in O.items()}
        for k in('o','h','l','c','qv','fund'): setattr(self,k,F[k])
        self.fp=F['fp'].fillna(0); self.taker=F['tb']/F['qv'].where(F['qv']>0); self.ret=(self.o.shift(-1)/self.o-1).fillna(self.c/self.o-1); self.net=self.ret.fillna(0)-self.fp
        self.med=self.qv.rolling(30,min_periods=15).median(); self.age=self.c.notna().cumsum().where(self.c.notna()); self.vol=self.c.pct_change(fill_method=None).rolling(30,min_periods=20).std(); self.rank=self.med.rank(axis=1,ascending=False)
R={}
for off in map(int,sys.argv[1:]):
    P=PO(off); m=lambda x,n:x.rolling(n,min_periods=max(1,int(n*.7))).mean(); s=lambda x,n:x.rolling(n,min_periods=int(n*.8)).sum(); sf=(2*P.taker-1)*P.qv; oi,oiv,ls,ta=(P.fact(k) for k in('oi_last','oiv_last','ls_mean','tta_mean'))
    F={f'tk{n}':m(P.taker,n) for n in(1,3,7,14,28)}|{f'fu{n}':m(P.fund,n) for n in(1,3,7,14)}|{'flow_oi7':s(sf,7)/m(oiv,7),'flow_oi28':s(sf,28)/m(oiv,28),'ls7':m(ls,7),'ls_chg':ls/m(ls,30),'oi7':oi/oi.shift(7),'oi30':oi/oi.shift(30),'tta7':m(ta,7)}
    G=Sig.__new__(Sig); G.P,G.R,G.c=P,{k:v.to_numpy(np.float32) for k,v in F.items()},{}
    T,Q=book_v2(P,G),trend(P); A=band(P,vol_target(P,T+Q),.002); R[off]=pnl(P,A); line(f'{off:02d}:00 final',R[off],'a15','2022'); line('   live rule',pnl(P,base(P)),'a15','2022'); del P,G,F,T,Q; gc.collect()
R=pd.DataFrame(R); R.to_parquet(HERE/'data/clock.parquet')
if {0,8,16}<=set(R): line('split 00/08/16',R[[0,8,16]].mean(axis=1),'a15','2022')
