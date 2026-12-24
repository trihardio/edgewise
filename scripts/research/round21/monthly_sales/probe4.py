import json,time,sys; from probe_cn import q; import datetime as D, collections
tz=D.timezone(D.timedelta(hours=8))
for ym in sys.argv[1:]:
    i=q('announcement',ym+'-01',ym+'-13'); n=i['last_page']; h=collections.Counter(); tot=0; a=collections.Counter()
    for p in range(1,n+1,6):
        try: d=q('announcement',ym+'-01',ym+'-13',p)['data']
        except Exception as e: print('page',p,'of',n,e, e.read()[:200] if hasattr(e,'read') else ''); break
        for z in d:
            k=D.datetime.fromtimestamp(z['publishAt'],tz).strftime('%d.%H'); a[k]+=1
            if '月營收' in z['title'] and '億元年' in z['title']: h[k]+=1
        time.sleep(.5)
    print(ym,'items',i['total'],'pages',n,'rev in sample',sum(h.values()),'x6'); print(' '.join(f'{k}h:{v}/{a[k]}' for k,v in sorted(h.items())),flush=True)
