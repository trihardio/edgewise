"""Why my Insider Scorecard makes 10.9% where the review's file has 7.7%: stock by stock on the 5-session trades."""
import ins; from ins import *
x,B=load(); ok=x.ok.values.copy(); x.ok=True; r,_=book(x,B); show("without the print rule",r,"2013-01-01"); x["ok"]=ok
m=pd.read_pickle(RR/"round19/review_us_factory/data/cmp.pkl"); m=m[m.has&(m.ent>0)]; p5=np.array([q[5] if hasattr(q,"__len__") else np.nan for q in m.path],"f8")
f=B.fwd(5)+0.; i=x.i.values; e=np.minimum(i+5,T-1); mine=f+np.exp(LI[e+1]-LI[i+1])-1; s=np.nan_to_num(x.q5.values,nan=-1)>=.9; d=mine-(p5-1); k=np.flatnonzero(s&ok&np.isfinite(d)&(yr[np.minimum(i,T-1)]>=2013)); print("picks",len(k),"mine",mine[k].mean(),"review",(p5-1)[k].mean(),"over 1% apart",(np.abs(d[k])>.01).sum(),"over 20%",(np.abs(d[k])>.2).sum())
t=x.iloc[k][["tk","src","p","mc","op","eo"]].assign(day=days[i[k]],mine=mine[k],rev=(p5-1)[k],d=d[k]); print(t.reindex(t.d.abs().sort_values(ascending=False).index).head(14).round(3).to_string(index=False)); w=t[(t.d.abs()>.01)]; print("by source",w.groupby("src").d.agg(["size","mean"]).to_dict(),"open/close kind",w.groupby(w.eo.notna()).d.agg(["size","mean"]).to_dict())
