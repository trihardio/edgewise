"""Bars of leavers Yahoo no longer serves, from round 19's survivor-free panel (R = total return, O = open / close). Then the event test and the book once more with everything in."""
from thrown import *
import thrown as th
U=Path(__file__).parents[2]/"round19/us_factory/data"
z=np.load(U/"meta.npz"); days=pd.DatetimeIndex(z["days"]); ck={k:j for j,k in enumerate(z["ciks"].astype(str))}; tk=pd.read_parquet(U/"tk.parquet"); tk["t"]=tk.tk.str.replace(r"[^A-Z]","",regex=True); tk["a"]=pd.to_datetime(tk.a); tk["b"]=pd.to_datetime(tk.b); tk=tk[tk.cik.isin(ck)]
R=np.load(U/"R.npy",mmap_mode="r"); O=np.load(U/"O.npy",mmap_mode="r"); CUT={}
x=events(1); got=[]
for r in x.itertuples():
    p=px(r.rem); bad=r.rem=="GOLD" or p is None or p.index[-1]<r.date or p.index[0]>r.date
    if not bad: continue
    q=tk[(tk.t==r.rem)&(tk.a<=r.date+pd.Timedelta(days=120))&(tk.b>=r.date-pd.Timedelta(days=120))]
    if q.empty: got.append(f"{r.rem}-"); continue
    j=ck[q.sort_values("n",ascending=False).cik.iloc[0]]; i=days.searchsorted(r.date); a=np.asarray(R[i-300 if i>300 else 0:i+260,j],"f8"); d=days[i-300 if i>300 else 0:i+260]; ok=np.isfinite(a); 
    if ok.sum()<30 or not ok[d>=r.date][:5].any(): got.append(f"{r.rem}-"); continue
    last=np.flatnonzero(ok)[-1]; a=np.nan_to_num(a)[:last+1]; o=np.asarray(O[i-300 if i>300 else 0:i+260,j],"f8")[:last+1]; o=np.where(np.isfinite(o)&(o>.3)&(o<3),o,1.); c=np.cumprod(1+a)
    f=pd.DataFrame({"open":c*o,"close":c,"adj_close":c},index=d[:last+1]); key=f"{r.rem}@{r.date.date()}"; f.to_parquet(D/"px"/f"{key}.parquet"); CUT[(r.rem,str(r.date.date()))]=key; got.append(f"{r.rem}+{last+1}")
print("dead names filled",len(CUT),"| "," ".join(got))
def fix(e): e=e.copy(); e["rem"]=[CUT.get((a,str(b.date())),a) for a,b in zip(e.rem,e.date)]; return e
E0,E1=fix(events(0)),fix(events(1)); 
for tag,E in (("during the year",E0),("with December",E1)):
    e=evtest(E); 
    for H in (20,60,125,250): a=e[H].dropna(); g=e.groupby("date")[H].mean().dropna(); print(tag,H,f"names {len(a)} {100*a.mean():+.1f} median {100*a.median():+.1f} up {100*(a>0).mean():.0f}% | dates {len(g)} {100*g.mean():+.1f} t{t(g)[0]:.1f}")
ed=evtest(E1); dc=ed[(ed.date.dt.month==12)&(ed.date.dt.day>=15)]; g=dc.groupby("date")[125].mean().dropna(); print("December leavers only 125:",f"{len(dc[125].dropna())} names {100*dc[125].mean():+.1f} by date {100*g.mean():+.1f} t{t(g)[0]:.1f}")
e=[]  # entry at the first day's close instead of its open
for r in E0.itertuples():
    p=px(r.rem); i=CAL.searchsorted(r.date)
    if p is None or i+125>=len(CAL): continue
    p=p.reindex(CAL).ffill(); 
    if np.isfinite(p.c.iloc[i]): e.append((r.date,(p.c.iloc[i+125]/p.c.iloc[i])/(Q.c[CAL[i+125]]/Q.c[CAL[i]])-1))
g=pd.DataFrame(e,columns=["d","r"]).groupby("d").r.mean(); print("bought at the close of the first day out: %.1f t %.1f"%(100*g.mean(),t(g)[0]))
q=Q.c.pct_change().reindex(CAL).fillna(0); B=pd.DataFrame({(d,H):book(E,H)[0] for d,E in ((0,E0),(1,E1)) for H in (20,60,125,250)}); DF=B.sub(q,axis=0); o=[]; pk=[]
for y in range(2016,2027): p=DF["2012":f"{y-1}-12-31"]; k=(p.mean()/p.std()).idxmax(); o.append(B[k][str(y)]); pk.append(f"{y}:{k[1]}{'+Dec' if k[0] else ''} {100*((1+B[k][str(y)]).prod()-1):.0f}/{100*((1+q[str(y)]).prod()-1):.0f}")
c=pd.concat(o); bil=pd.read_parquet(D/"px"/"BIL.parquet").adj_close.pct_change().reindex(CAL).fillna(0)
def show(c,tag): b=bil[c.index]; d=c-q[c.index]; s=stats(c); print(tag,f"{s['cagr']:.1f}% Sharpe over bills {(c-b).mean()/c.std()*252**.5:.2f} fall {s['dd']:.0f} diff t {t(d)[0]:.2f}")
show(c,"ROLLING all names"); print(" ".join(pk)); show(c[:"2025"],"  to 2025"); show(q["2016":"2025"],"  QQQ to 2025"); m=B[[(0,h) for h in (20,60,125,250)]].mean(axis=1)["2016":]; show(m,"no choice, four holds"); show(m[:"2025"],"  to 2025")
print("no choice by year"," ".join(f"{y}:{100*((1+g).prod()-1):.0f}" for y,g in m.groupby(m.index.year)))
c.rename("ret").rename_axis("date").to_csv(D.parent/"returns_thrown_out_rebuild.csv"); m.rename("ret").rename_axis("date").to_csv(D.parent/"returns_thrown_out_no_choice.csv")
