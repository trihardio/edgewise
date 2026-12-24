from us import *
t=pd.read_parquet(D/"rd_eve.parquet"); t=t[(t.hs<.005)&(t.mc>=5e8)&t["last"].notna()&t.op.notna()&t.c.notna()]; q=t[(t.z>.95)&t.b5.notna()]; b=q.b5/q["last"]-1; o=q.op/q["last"]-1
print("fills within 5 bps of the old close:",(b.abs()<.0005).mean().round(3),"of those the opening moved over 2%:",(o[b.abs()<.0005].abs()>.02).mean().round(3),"n",(b.abs()<.0005).sum())
print("fills under the old close while the opening is 2% up:",((b<0)&(o>.02)).mean().round(3)); r=(q.c/q.b5-1)
for a,z in ((-1,-.02),(-.02,-.0005),(-.0005,.0005),(.0005,.02),(.02,.05),(.05,.1),(.1,1)): m=(b>a)&(b<=z); print(f"evening price {100*a:+.2f} to {100*z:+.2f}%: n {m.sum()} evening to opening {100*(q.op/q.b5-1)[m].mean():+.2f} to close {100*r[m].mean():+.2f} med {100*r[m].median():+.2f}")
print("volume known",(t.v5>0).mean().round(3),t.groupby(yr[t.i.values]).v5.apply(lambda v:(v>0).mean().round(2)).to_dict()); w=q[q.v5>0]; print("dollars in 30 minutes, quarter/median/three quarters",w.v5.quantile([.25,.5,.75]).round(0).tolist(),len(w))
e=t[(t.z>.95)]; print("reports over .95 by year",e.groupby(yr[e.i.values]).size().to_dict(),"with a fill",q.groupby(yr[q.i.values]).size().to_dict())
al=pd.read_parquet(D/"rd_eve.parquet"); al=al[(al.hs<.005)&(al.mc>=5e8)&(al.z>.95)]; print("gap (table) with evening bars",100*al.gap[al["last"].notna()].mean().round(4),"without",100*al.gap[al["last"].isna()].mean().round(4),al["last"].isna().mean().round(2)); print("top moves to close",r.sort_values().tail(6).round(2).tolist(),r.sort_values().head(5).round(2).tolist())
print("delay to fill minutes, quarters",q.w5.quantile([.25,.5,.75]).tolist(),"acceptance minute of day quarters",q.mn.quantile([.1,.5,.9]).round(0).tolist())
