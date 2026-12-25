"""Self-check: share data reach the last month end used, no month-end signal uses the same day, pay days are right, fall after the fix by year."""
import me, fx6; from fxlib import *; from jpcal import *
x=me.month_move(); print('S&P table ends',x.index[-1].date()); P,D,mtd,pos=me.setup(); k=pos==-1; print('last month ends',[(str(d)[:10],round(100*mtd[d],1)) for d in D[k][-6:]])
d=D[k][-1]; prev=x.index[x.index<d][-1]; b=x[x.index<pd.Timestamp(d.year,d.month,1)].iloc[-1]; assert abs(np.log(x[prev]/b)-mtd[d])<1e-9
J=bank_days('2026-12-01','2027-02-26'); g=gotobi(J); print('pay days ahead',[str(a)[:10] for a in g.index[g>0]]); assert pd.Timestamp('2026-12-30') in g.index[g>0] and pd.Timestamp('2027-01-08') in g.index[g>0]
p=fx6.P; y=(p['10:15']-p['09:55'])[fx6.go.values>0]*1e4; print('move 09:55 to 10:15 on pay days',' '.join(f'{a%100:02d}:{v.mean():+.1f}' for a,v in y.groupby(y.index.year)))
