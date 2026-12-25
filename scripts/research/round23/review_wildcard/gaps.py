import rebuild as b, pandas as pd, numpy as np, warnings, sys; warnings.filterwarnings('ignore')
W='scripts/research/round23/wildcard/'; sys.path.insert(0,W)
r,pk,V=b.book(1); L=lambda f: pd.read_csv(W+'data/'+f,index_col=0,parse_dates=True).ret
py=L('ret_pay_day_yen.csv'); me=L('ret_me.csv'); a=pd.concat([r.long+r.short+r.hol,py,r.mePre+r.mePost,me],axis=1,keys=['tk','labtk','me','labme'])['2009':'2026-12-10'].fillna(0)
print('corr Tokyo legs %.3f, month end %.3f'%(a.tk.corr(a.labtk),a.me.corr(a.labme)),'sums',(a.sum()*100).round(2).to_dict())
for y0,y1 in (('2009','2012'),('2013','2016'),('2017','2026')): z=a[y0:y1]; print(y0,y1,'corr tk %.3f me %.3f'%(z.tk.corr(z.labtk),z.me.corr(z.labme)))
p=b.rd('tk_USDJPY')
for d in ('2011-03-18','2010-09-15','2011-10-31'):
    print(d,b.tag[d],p.loc[d,['08:00','08:30','09:00','09:15','09:30','09:54','09:55','10:05','10:15','10:20','10:30']].round(2).tolist()); y=int(d[:4])
    print('  my picks',[b.SETS and list(V['L'].columns)[i] for i in pk['long'][y]][:9],[list(V['S'].columns)[i] for i in pk['short'][y]][:9])
import jpcal
J=jpcal.bank_days('2001-01-01','2026-12-24'); B=b.days[b.bank.values]; print('calendar: lab-only bank days',[str(x.date()) for x in J.difference(B)][:12],'mine only',[str(x.date()) for x in B.difference(J)][:12])
