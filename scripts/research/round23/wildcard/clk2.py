from fxlib import *
a=panel().USDJPY_c; h=hist('usdjpy').USDJPY_c
for y in range(2017,2025):
    o=[]
    for m in ('01','03','07','10','11'):
        r=np.log(a[f'{y}-{m}']).diff(); q=np.log(h[f'{y}-{m}']).diff(); o.append(' '.join('%.2f'%r.corr(q.shift(k)) for k in (-60,0,60)))
    print(y,'Jan Mar Jul Oct Nov, shift -60 0 60:',' | '.join(o))
