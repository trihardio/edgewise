"""How exact must the order at the fix be? The pay-day legs with the turn forced to one minute, chosen each January like the main rule."""
from yen3 import *
V=allv(1.)
for t in ('09:52','09:53','09:54','09:55','09:56','09:57'):
    W=V[[c for c in V if (c[0]=='up' and c[2]==t) or (c[0]=='dn' and c[1]==t)]]; y,_=pick(W,W,outs='10:30',share=4); print('turn at',t,stat(y)[35:],'| since 2017',stat(y['2017':])[35:59])
import me; P,D,mtd,pos=me.setup(); r=pd.concat([allv(1.,add=0)['dn'][('09:55','10:20')],allv(1.)['up'][('08:30','09:54')]],axis=1).sum(axis=1); r=r[r!=0]; w=r.index.year
for lab,k in (('2009-16',(w>=2009)&(w<2017)),('2017-21',(w>=2017)&(w<2022)),('2022-26',w>=2022)): x=r[k]*1e4; print('one fixed version, 08:30-09:54 and 09:55-10:20',lab,'net %.2f bp a pay day, t %.1f, n %d'%(x.mean(),x.mean()/x.std()*len(x)**.5,len(x)))
