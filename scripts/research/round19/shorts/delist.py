"""Binance delisting notices (spot or perp, not Monitoring Tags): short the perp at the first hourly open 5+ minutes after the notice. Slippage 30 bps a side."""
from trade import *; from hedges import series
sys.path.insert(0,str(R/"round16/p2_data")); import panel
H=series(); C=pd.read_csv(ROOT/"data/results/research/crypto_round10/event_shorts/events.csv"); C["t"]=pd.to_datetime(C.t,format="ISO8601",utc=True)
C=C[C.type.isin(["spot_delist","perp_delist"])&C.perp.notna()].sort_values("t"); C["last"]=C.groupby("perp").t.shift(1); C=C[~((C.t-C["last"]).dt.days<30)]
BARS={}
for r in C.itertuples():
    try: h=panel.load(r.perp,"1h","binance")
    except Exception: continue
    ix=h.index.as_unit("ns"); h.index=ix; e=(r.t+pd.Timedelta(minutes=5)).ceil("h"); 
    if e not in ix: continue
    w=h[(ix>=e-pd.Timedelta(hours=400))&(ix<e+pd.Timedelta(days=40))]; f=lib.funding("binance",r.perp); fu=pd.Series(0.,w.index)
    if f is not None: f.index=pd.DatetimeIndex(f.index).as_unit("ns").round("h"); fu=f.groupby(level=0).sum().reindex(w.index).fillna(0)
    a=np.column_stack([w.index.asi8/3.6e12,w.open,w.high,w.low,w.close,w.quote_volume,fu]).astype(float).copy(order="C"); i=w.index.get_loc(e)
    if i<30: continue
    pc=np.r_[np.nan,a[:-1,4]]; tr=np.fmax(a[:,2],pc)-np.fmin(a[:,3],pc); n0=i-1 if (e-r.t)<pd.Timedelta(hours=1) else i   # hours closed before the notice
    atr=np.nanmean(tr[n0-24:n0])/a[i,1]; BARS[(r.perp,r.t)]=(a,i,atr,r.type,np.median([a[max(0,i-24*j-24):i-24*j or None,5].sum() for j in range(7)]))
print("events",len(BARS),pd.Series([k[1].year for k in BARS]).value_counts().sort_index().to_dict())
def sim(mult,days,tgt=0.,part=0.,be=0.,trail=0.,slip=.003,k=1.,late=0,typ=None,lo=.02):
    Tt=[];Ms=[];n=0; p=lambda x:x.ctypes.data_as(ctypes.c_void_p)
    for (s,tm),(a,i,atr,ty,qv) in BARS.items():
        if typ and ty!=typ: continue
        d=np.array([max(mult*atr,lo)]); e=np.array([i+late],np.int32); ps=PS(tgt,1.,part,be,trail,3.,days,1,5e-4*k,slip*k,0); o=np.empty((1,5)); mk=np.empty((60,4)); nk=ctypes.c_int()
        if i+late>=len(a) or not SO.run(p(a),len(a),p(e),p(d),1,ctypes.byref(ps),p(o),p(mk),ctypes.byref(nk),60): continue
        m=mk[:nk.value].copy(); m[:,0]=n; Ms.append(m); Tt.append(("binance:"+s,int(a[i+late,0]//24),int(a[int(o[0,1]),0]//24),d[0],o[0,2],o[0,3],int(o[0,4]))); n+=1
    T=pd.DataFrame(Tt,columns="key d0 d1 dist R pnl why".split()); T["t"]=pd.to_datetime(T.d0,unit="D"); return T,np.concatenate(Ms)
if __name__=="__main__":
    G={}
    for mult in (2,4,8):
        for days in (3,7,14):
            T,M=sim(mult,days); x=book(T,M,.01,.2,1.,H.alt,2,end="2026-11-30"); y=book(T,M,.01,.2,1.,end="2026-11-30"); s=stat(x,"2021-01-01"); s2=stat(y,"2021-01-01"); G[(mult,days)]=x
            R2=sim(mult,days,k=2)[0].R.mean(); print(mult,days,"n",len(T),"R %.2f R2x %.2f pnl%% %.1f"%(T.R.mean(),R2,T.pnl.mean()*100),"| hedged cagr %.1f sr %.2f dd %.1f"%tuple(s.values()),years(x["2022":]),"| plain sr %.2f dd %.1f"%(s2["sr"],s2["dd"]))
    pd.to_pickle(G,HERE/"out/delist_grid.pkl")
