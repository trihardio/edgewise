import sys, json, time; sys.path.insert(0,'src')
from lemma.data import lse
c=lse.client()
for a in [('NVDA','5m','2024-02-22','2024-02-22'),('NVDA','1m','2024-02-22','2024-02-22'),('NVDA','5m','2017-01-01','2026-12-01'),('NVDA','tick','2024-02-22','2024-02-22')]:
    e=c.estimate('us_stocks',*a); e.pop('availability',None); print(json.dumps(e,default=str)[:900])
for i in range(4): print(c.usage()['rows']['used_today'], time.strftime('%T')); time.sleep(8)
