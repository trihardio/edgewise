from slice import *
d=t[t.spec=='limit:intraday'].copy()
print(g(d,'level')); print(g(d,['level','side'])); print(g(d,'met'))
d['h']=pd.to_datetime(d.opened,unit='s').dt.hour//4*4; print(g(d,'h'))
print(g(d,['btc','side'])); print(g(d,['alts','side'])); print(g(d,'rr'))
d['wait_h']=((d.opened-d.created)/3600).round(); print(g(d,pd.cut(d.wait_h,[-1,0,1,2,4,8,24])))
