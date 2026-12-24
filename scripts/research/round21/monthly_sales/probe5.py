import json,time,urllib.request,datetime as D; from probe_cn import UA
tz=D.timezone(D.timedelta(hours=8)); B='https://api.cnyes.com/media/api/v1/newslist/category/announcement?limit=30'
def go(tag,ex,p=1):
    try: i=json.load(urllib.request.urlopen(urllib.request.Request(B+f'&page={p}'+ex,headers=UA),timeout=40))['items']
    except Exception as e: print(tag,e); return
    f=lambda z:D.datetime.fromtimestamp(z['publishAt'],tz).strftime('%m-%d %H:%M'); d=i['data']; print(tag,'total',i['total'],f(d[0]) if d else '',f(d[-1]) if d else '',flush=True); time.sleep(1)
s=lambda *a:int(D.datetime(*a,tzinfo=tz).timestamp())
go('10 00-01h',f"&startAt={s(2017,3,10)}&endAt={s(2017,3,10,1)}")
go('10 12-13h',f"&startAt={s(2017,3,10,12)}&endAt={s(2017,3,10,13)}")
go('10 same sec',f"&startAt={s(2017,3,10,16)}&endAt={s(2017,3,10,16)}")
go('10 same day p30',f"&startAt={s(2017,3,10)}&endAt={s(2017,3,10,23)}",30)
go('asc',f"&startAt={s(2017,3,10)}&endAt={s(2017,3,10,23)}&order=asc")
go('sort',f"&startAt={s(2017,3,10)}&endAt={s(2017,3,10,23)}&sort=asc&orderBy=publishAt")
for d in (8,9,10,11): go(f'day {d}',f"&startAt={s(2017,3,d)}&endAt={s(2017,3,d,23)}")
