"""60 books of random names with the same number of slots and the same keep rule (a name draws a new random score each month)."""
from sim import *; import sys
d=load(); L=[]; q=d.y>=2015
for s in range(int(sys.argv[1])):
    o=orders(d,None,speed=False,kinds=('mix',),seed=s,top=90); r,tn,_=book(d,o['mix'],20,4,detail=True); L.append(stat(np.where(q,r,np.nan))+(tn,))
L=np.array(L); print('random books',len(L),'mean %.1f best %.1f | Sharpe mean %.2f best %.2f | turnover %.1f'%(L[:,0].mean(),L[:,0].max(),L[:,1].mean(),L[:,1].max(),L[:,3].mean()))
