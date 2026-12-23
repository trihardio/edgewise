"""Taiwan quarterly income statements, every company in one page a quarter (MOPS summary, 2013 on, figures add up from January). -> data/tw/is_<board>_<year>q<k>.parquet. Resumes.
Columns: code, sales, gross, op, net, eps (thousand dollars; eps dollars a share)."""
import re, time, pathlib, requests, pandas as pd
TW = pathlib.Path(__file__).parent / 'data/tw'; S = requests.Session(); S.headers['User-Agent'] = 'paper-research-reader'; cell = lambda s: re.sub(r'<[^>]+>|\s|&nbsp;', '', s); num = lambda s: pd.to_numeric(s.replace(',', ''), errors='coerce')
want = dict(sales=('營業收入', '收益', '淨收益'), gross=('營業毛利（毛損）淨額', '營業毛利（毛損）'), op=('營業利益（損失）', '營業利益'), net=('本期淨利（淨損）', '本期稅後淨利（淨損）'), eps=('基本每股盈餘（元）',))
for y in range(2026, 2012, -1):
    for q in (4, 3, 2, 1):
        for b in ('sii', 'otc'):
            f = TW / f'is_{b}_{y}q{q}.parquet'
            if f.exists() or (y == 2026 and q == 4): continue
            for k in range(6):
                try: r = S.post('https://mopsov.twse.com.tw/mops/web/ajax_t163sb04', data=dict(encodeURIComponent=1, step=1, firstin=1, off=1, isQuery='Y', TYPEK=b, year=y - 1911, season=f'0{q}'), timeout=90); break
                except requests.RequestException as e: print(str(e)[:60], flush=True); time.sleep(15)
            else: raise SystemExit('gave up')
            time.sleep(3.5); t = r.content.decode('utf-8', 'replace'); out = []
            for tab in re.split(r'<table', t)[1:]:
                head = [cell(h) for h in re.findall(r'<th[^>]*>(.*?)</th>', tab, re.S)]
                if '公司代號' not in head: continue
                ix = {k: next((head.index(c) for c in v if c in head), None) for k, v in want.items()}
                for row in re.findall(r'<tr[^>]*>(.*?)</tr>', tab, re.S):
                    c = [cell(v) for v in re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)]
                    if len(c) == len(head) and re.fullmatch(r'\d{4}', c[0]): out.append([c[0]] + [num(c[i]) if i is not None else None for i in ix.values()])
            x = pd.DataFrame(out, columns=['code', *want]); print(b, y, q, len(x), 'eps', x.eps.notna().sum(), 'gross', x.gross.notna().sum(), flush=True)
            if len(x) > 100: x.to_parquet(str(f) + '.part'); pathlib.Path(str(f) + '.part').rename(f)
print('done')
