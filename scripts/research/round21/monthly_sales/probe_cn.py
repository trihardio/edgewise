import json,urllib.request,datetime as D,time,sys
UA={'User-Agent':'paper-research-reader'}; tz=D.timezone(D.timedelta(hours=8))
def q(cat,a,b,page=1,limit=30):
    s=int(D.datetime.fromisoformat(a).replace(tzinfo=tz).timestamp()); e=int(D.datetime.fromisoformat(b).replace(tzinfo=tz).timestamp())
    u=f'https://api.cnyes.com/media/api/v1/newslist/category/{cat}?startAt={s}&endAt={e}&limit={limit}&page={page}'
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30))['items']
if __name__=='__main__':
    for cat in sys.argv[1].split(','):
        for a,b in(('2014-08-08','2014-08-09'),('2018-08-10','2018-08-11'),('2023-08-10','2023-08-11'),('2026-12-10','2026-12-11')):
            try: i=q(cat,a,b)
            except Exception as x: print(cat,a,repr(x)[:80]); continue
            t=[x['title'] for x in i['data']]; print(cat,a,i.get('total'),i.get('last_page'),D.datetime.fromtimestamp(i['data'][0]['publishAt'],tz) if t else '', ' | '.join(x[:22] for x in t[:3]), 'rev:',sum('營收' in x for x in t)); time.sleep(1.5)
