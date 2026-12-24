import sys; sys.argv=['x','0']; sys.path.insert(0,'scripts/research/round21/review_coin_calendar')
from stress import *
ev=prep(L)
for v in ev:
    if v['age']<30: print(v['sym'],round(v['age'],1),'vol',v['vol'],'size',round(min(.3,.25*.06/v['vol']) if v['vol']>0 else .25,3))
for g in(('any',168,'be','eq'),('nd',168,'be','eq'),('any',168,'be','vol')):
    a,_=sim(ev,*g); print(g,yrs(a),stats(a))
