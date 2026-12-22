"""New facts: trade size and trade count, flow quality, cross-venue funding. Each alone, both signs readable from gross."""
from core import *
P=Panel(); G=Sig(P); base_=pnl(P,pd.read_parquet(HERE/'data/T_E3.parquet'))
n=pd.DataFrame({k:pd.read_parquet(p)['n'] for k in P.cols if (p:=HERE/f"data/perp_n/{k.split(':')[1]}.parquet").exists()}).reindex(index=P.idx,columns=P.cols)
n=n.where(n>0); ats=np.log(P.qv/n); m=lambda x,k:x.rolling(k,min_periods=int(k*.7)).mean()
sf=(2*P.taker-1); lr=np.log(P.c).diff()
F={}
F['ats_lvl']=m(ats,7); F['ats_chg7_90']=m(ats,7)-m(ats,90); F['ats_chg3_30']=m(ats,3)-m(ats,30)
F['n_chg7_90']=np.log(m(n,7)/m(n,90)); F['n_chg3_30']=np.log(m(n,3)/m(n,30))
F['flow_big7']=(sf*(ats-m(ats,30))).rolling(7,min_periods=5).mean()          # buying on days of large tickets
F['flow_wn7']=(sf*n).rolling(7,min_periods=5).sum()/n.rolling(7,min_periods=5).sum()
F['flow_t7']=m(sf,7)/sf.rolling(30,min_periods=20).std()                      # steadiness of the buying
F['flow_t28']=m(sf,28)/sf.rolling(28,min_periods=20).std()
F['flow_acc']=m(sf,7)-m(sf,28)
F['flow_noret7']=None; F['flow_noret28']=None
# buying that price has not answered: flow rank minus return rank
u=P.uni(100); F['flow_noret7']=pct(m(sf,7),u)-pct(lr.rolling(7).sum(),u); F['flow_noret28']=pct(m(sf,28),u)-pct(lr.rolling(28).sum(),u)
F['flow_andret28']=pct(m(sf,28),u)+pct(lr.rolling(28).sum(),u)
F['sf_impulse60']=m(sf,60); F['sf_120']=m(sf,120)
F['fund_disagree']=pct(m(sf,7),u)*(-pct(m(P.fund,3),u))
nb=P.fact('nbuy'); F['nbuy60']=nb.rolling(60,min_periods=40).mean()
sp=None
for k,f in F.items():
    T=0
    for top in (40,80):
        U=P.uni(top); T=T+hold(fifths(P,pct(f,U).where(U)),10)
    T=T/2; x0,x=pnl(P,T,0),pnl(P,T)
    print(f"{k:16} gross 20-21 {g(x0['2020-09':'2021']):5.2f} 22-23 {g(x0['2022':'2023']):5.2f} 24-26 {g(x0['2024':]):5.2f} | net {g(x['2022':]):5.2f} c {x['2022':].corr(base_['2022':]):.2f}")
    csv.writer(open(HERE/'trials.csv','a',newline='')).writerow(['a9',k,'2022','2026',round(g(x['2022':]),3),'','','',years(x)])
