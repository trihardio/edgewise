"""Does the whole US account live through the worst weeks of 2008 and 2020? Engine A 0.215, desk 0.785, Overlooked at `z` of the US money, day half flat at night."""
from over import *
z=1/3; q=make("over5",z,auc=1,dayfirst=.1); m=(yr>=2016)&(np.arange(T)<LAST_T); px=lambda s:(lambda d:d.adj if "adj" in d else d.iloc[:,0])(pd.read_parquet(RS/f"round19/wildcard/data/us/{s}.parquet"))
P={}
for s in ("SPY","IWM","QQQ"):
    try: P[s]=px(s)
    except Exception as e: print(s,"missing here",e)
d=pd.read_parquet(RS/"round20/idx_regime/data/y/QQQ.parquet"); c={str(x).lower():x for x in d.columns}; print("QQQ columns",list(c)[:8],str(d.index[0])[:10]); k=next(x for x in ("adj","adj close","adjclose","close") if x in c); d=d.set_index(c["date"]) if "date" in c else d; P["QQQ"]=d[c[k]].astype(float)
for s in P: P[s].index=pd.DatetimeIndex(pd.to_datetime(P[s].index,utc=True)).tz_localize(None).normalize()
if "IWM" not in P or "QQQ" not in P:
    import glob
    for s in ("IWM","QQQ"):
        g=[f for f in glob.glob(str(RS/"round*/**/data/**/*.parquet"),recursive=True) if Path(f).stem.upper() in (s,s+"_YAHOO","NASDAQ-"+s)]; print(s,[f.split("research/")[1] for f in g][:6])
X=pd.DataFrame(P).pct_change(fill_method=None); w5=pd.DataFrame(P).pct_change(5,fill_method=None)
for a,b_ in (("2008-01-01","2009-03-31"),("2020-02-01","2020-04-30")): print("worst five sessions",a[:4],{s:(str(w5[s][a:b_].idxmin())[:10],round(100*w5[s][a:b_].min(),1)) for s in P})
# 1. replay 2016-26: what is left over the holding margin after each day's move (small companies 50% and 100%, 3x funds 90%, TWM 60% of its price, Session Reports 30%)
en=fr("round22/review_refill/returns_engine_a_one_account.csv"); dk=US.desk_new_1.reindex(DI).fillna(0).values
for small in (.5,1.):
    o=make("over5",z,small=small,auc=1,dayfirst=.1); req=r1(NIGHT(small))+o["L"]*small+.3*o["h"]; r=WE*en+WD*dk+o["ret"]; left=1+r-req; l0=1+WE*en+WD*dk-r1(NIGHT(small)); t=np.argmin(np.where(m,left,9)); print(f"replay, small {small}: least margin left {left[m].min():.2f} on {days[t]} (without overlay {l0[m].min():.2f}); days under zero {(left[m]<0).sum()} (without {(l0[m]<0).sum()}); worst five days of the account {100*pd.Series(r).rolling(5).sum()[m].min():.1f}% (without {100*pd.Series(r-o['ret']).rolling(5).sum()[m].min():.1f}%)")
# 2. shock table: five days of the worst week, books full or as usual, small companies fall 1.2 x IWM + 5 points, no edge, broker lifts small companies to 75% or 100% that week, forced sales cost 5%
lo,he=USE.lots.values[m],USE.hedge.values[m]; L,hh=q["L"][m],q["h"][m]; tot=WD*lo+L
st8={"usual evening":(np.median(lo),np.median(he),np.median(L[L>0]) if (L>0).any() else 0),"full (1 evening in 20)":(np.quantile(lo,.95),0.,np.quantile(L,.95)),"fullest ever, no hedge":(lo.max(),0.,L.max())}; rows=[]
for wk,(i,s_,qq) in {"2008":(w5.IWM["2008":"2009-03"].min(),w5.SPY["2008":"2009-03"].min(),w5.QQQ["2008":"2009-03"].min()),"2020":(w5.IWM["2020-02":"2020-04"].min(),w5.SPY["2020-02":"2020-04"].min(),w5.QQQ["2020-02":"2020-04"].min()),"2008 week in one night":(w5.IWM["2008":"2009-03"].min(),0,w5.QQQ["2008":"2009-03"].min())}.items():
    for nm,(l,h,o) in st8.items():
        for up in (.5,.75,1.):
            sm=max(1.2*i-.05,-1); e3=max((1+qq/5)**5-1,-1) if False else max((1+3*qq/5)**5-1,-.98); eq=1+WE*e3+WD*(l*sm-h*i)+o*sm-o*i; base=1+WE*e3+WD*(l*sm-h*i); hold=WE*(1+e3)*.9+up*(WD*l+o)*(1+sm)+.3*(WD*h+o)*(1+i); short=max(0,hold-eq); hb=WE*(1+e3)*.9+up*WD*l*(1+sm)+.3*WD*h*(1+i); sell=short/up if up>.05 else 0; rows.append((wk,nm,up,round(100*(base-1),1),round(100*(eq-1),1),round(100*max(0,hb-base),1),round(100*short,1),round(100*sell,1),round(100*(eq-1-.05*sell),1)))
print(pd.DataFrame(rows,columns="week state small_margin loss_without loss_with call_without call_with must_sell loss_after_sale".split()).to_string(index=False))
# 3. 2007-10 to 2009-06 with no edge anywhere except Engine A's own file: small companies 1.2 x IWM at 40% of the desk, hedge by the desk's filter (126 sessions), overlay at its usual size with a hedge
I=X["2007-06-01":"2009-06-30"].dropna(); li_=(np.log(P["IWM"])-np.log(P["SPY"])).reindex(I.index); f=(li_<li_.shift(126)).astype(float).shift(1).fillna(1); dd=pd.read_csv(RS/"round22/review_refill/returns_engine_a_one_account.csv"); e_=pd.Series(dd.iloc[:,1].to_numpy(float),pd.to_datetime(dd.iloc[:,0],utc=True).dt.tz_localize(None).dt.normalize()).reindex(I.index).fillna(0)
for nm,o in (("without",0.),("overlay usual",.11),("overlay full",.3)):
    r=WE*e_+WD*.4*(1.2*I.IWM-f*I.IWM-.0003)+o*(.2*I.IWM-.0004); c=(1+r).cumprod(); print("2007-06 to 2009-06, no edge:",nm,"end",round(100*(c.iloc[-1]-1),1),"fall",round(100*(1-c/c.cummax()).max(),1),"worst five days",round(100*r.rolling(5).sum().min(),1))
