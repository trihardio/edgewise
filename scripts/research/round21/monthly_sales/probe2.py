from probe_cn import q; import time,re,sys
for y in range(2009,2027):
    for m in (3,8,11):
        try: i=q('announcement',f'{y}-{m:02d}-10',f'{y}-{m:02d}-11',2)
        except Exception as x: print(y,m,repr(x)[:60]); continue
        t=[x['title'] for x in i['data']]; r=[x for x in t if '營收' in x]
        print(y,m,i.get('total'),'rev on page 2:',len(r),(r or t or [''])[0][:40],flush=True); time.sleep(1.2)
