"""Why my rolling years differ from the lab's, and a control group: US stocks of the same size and one-year return on the same day."""
from thrown import *
import duckdb
q=Q.c.pct_change().reindex(CAL).fillna(0)
def roll(xs,tag):
    R=pd.DataFrame({(d,H):book(x,H)[0] for d,x in xs.items() for H in (20,60,125,250)}); DF=R.sub(q,axis=0); o=[]; pk=[]
    for y in range(2016,2027): p=DF[:f"{y-1}-12-31"]["2012":]; k=(p.mean()/p.std()).idxmax(); o.append(R[k][str(y)]); pk.append(f"{y}:{k[1]}{'+Dec' if k[0] else ''} {100*((1+R[k][str(y)]).prod()-1):.0f}")
    c=pd.concat(o); d=c-q[c.index]; print(tag,"%.1f%% a year, diff t %.2f"%(stats(c)["cagr"],t(d)[0]),"to 2025: %.1f"%stats(c[:"2025"])["cagr"]," ".join(pk)); return c
lab_out=["LMCK","BATRA","BATRK","WTW"]
E0,E1=events(0),events(1); roll({0:E0,1:E1},"my events"); roll({0:E0[~E0.rem.isin(lab_out)],1:E1[~E1.rem.isin(lab_out)]},"without LMCK BATRA BATRK WTW")
rng=np.random.default_rng(1); res=[]
for i in range(20):
    kill=set(rng.choice(E0.index[~E0.rem.isin(["STRZA","GOLD","ENDP","DISH"])],2,replace=False)); names=set(E0.loc[list(kill)].rem); a=E0[~E0.index.isin(kill)]; b=E1[~(E1.rem.isin(names)&E1.date.isin(E0.loc[list(kill)].date))]
    R=pd.DataFrame({(d,H):book(x,H)[0] for d,x in {0:a,1:b}.items() for H in (20,60,125,250)}); DF=R.sub(q,axis=0); o=[]
    for y in range(2016,2027): p=DF["2012":f"{y-1}-12-31"]; o.append(R[(p.mean()/p.std()).idxmax()][str(y)])
    c=pd.concat(o); res.append(stats(c)["cagr"])
print("rolling a year with two of the names left out at random, 20 draws:",np.round(np.sort(res),1),"QQQ %.1f"%stats(q["2016":])["cagr"])
# control group
D0=duckdb.connect(); D0.sql("set memory_limit='600MB'"); D0.sql("set threads=2"); U=Path(__file__).parents[2]/"round19/us_factory/data/defeatbeta/data/US"
m=pd.read_parquet(D/"mcap.parquet"); m["d"]=pd.to_datetime(m.d); m["me"]=m.d.dt.strftime("%Y-%m"); e=evtest(E0)[["date","tk",125]].dropna(); rows=[]
for r in e.itertuples():
    p=px(r.tk); i=CAL.searchsorted(r.date); 
    if i+125>=len(CAL): continue
    k=(pd.Period(r.date,"M")-1).strftime("%Y-%m"); g=m[(m.me==k)&(m.dv>.25*m.mc)&(m.sector!="Financial Services")]; z=g[g.symbol==MAP.get(r.tk,r.tk)]
    size=float(z.mc.iloc[0]) if len(z) else 1.5e10; pool=g[(g.mc>size/2.5)&(g.mc<size*2.5)&(g.symbol!=MAP.get(r.tk,r.tk))].symbol.tolist()
    ds=[CAL[max(i-252,0)],CAL[i-1],CAL[i],CAL[i+125]]; s=",".join(f"'{a}'" for a in pool); w=D0.sql(f"select symbol,cast(report_date as varchar)[:10] d,open,close from '{U}/stock_prices.parquet' where symbol in ({s}) and cast(report_date as varchar)[:10] in ({','.join(repr(str(x.date())) for x in ds)})").df()
    c_=w.pivot_table(index="symbol",columns="d",values="close"); o_=w.pivot_table(index="symbol",columns="d",values="open"); a,b,c1,d1=[str(x.date()) for x in ds]; past=(c_[b]/c_[a]-1); fwd=(o_[d1]/o_[c1]); mine=p.c[CAL[i-1]]/p.c.reindex(CAL).iloc[max(i-252,0)]-1; mine=mine if np.isfinite(mine) else past.median()
    y=pd.DataFrame({"p":past,"f":fwd}).dropna(); y=y.iloc[(y.p-mine).abs().argsort()[:10]]; qf=Q.o[ds[3]]/Q.o[ds[2]]; rows.append((r.date,r.tk,mine,getattr(r,"_3"),(y.f/qf-1).mean(),len(pool)))
f=pd.DataFrame(rows,columns="date tk past own ctl pool".split()); f["d"]=f.own-f.ctl; g=f.groupby("date")[["own","ctl","d"]].mean(); print("CONTROL",len(f),"names",len(g),"dates | own %.1f control %.1f difference %.1f t %.2f"%(*(100*g.mean()),t(g.d)[0])); g=g[:"2025"]; print("  before 2026: own %.1f control %.1f difference %.1f t %.2f"%(*(100*g.mean()),t(g.d)[0])); print("  "+" ".join(f"{r.tk}:{100*r.own:.0f}/{100*r.ctl:.0f}" for r in f[f.date>="2025"].itertuples()))
