import json,time,urllib.request; from probe_cn import UA,q; import datetime as D
tz=D.timezone(D.timedelta(hours=8))
def raw(u):
    t=time.time(); r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read(); return r,time.time()-t
s=int(D.datetime(2017,3,10,tzinfo=tz).timestamp()); base='https://api.cnyes.com/media/api/v1/newslist/category/announcement'
for lim in (30,100,300,1000):
    r,t=raw(f'{base}?startAt={s}&endAt={s+86400}&limit={lim}&page=1'); d=json.loads(r)['items']; print(lim,len(d['data']),len(r),round(t,1)); time.sleep(2)
x=[z for z in d['data'] if '營收' in z['title']][0]; print({k:str(v)[:120] for k,v in x.items()})
h={}
for z in d['data']:
    if '月營收' in z['title']: k=D.datetime.fromtimestamp(z['publishAt'],tz).strftime('%d %H'); h[k]=h.get(k,0)+1
print(sorted(h.items()))
for u in ('https://api.cnyes.com/media/api/v1/search?q=%E6%9C%88%E7%87%9F%E6%94%B6&limit=5','https://api.cnyes.com/media/api/v1/newslist/category/announcement?keyword=%E6%9C%88%E7%87%9F%E6%94%B6&limit=5&startAt=%d&endAt=%d'.replace('%d','{}').format(s,s+86400)):
    try: r,t=raw(u); print(r[:300].decode('utf8','ignore'))
    except Exception as e: print(repr(e)[:80])
    time.sleep(2)
