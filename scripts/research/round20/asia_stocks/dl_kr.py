"""Korea: live list + delisted list (kind.krx.co.kr), daily bars and foreign ownership % per stock (Naver). data/kr/."""
import re, time, pathlib, json, requests, pandas as pd
B = pathlib.Path(__file__).parent / 'data'; OUT = B / 'kr'; OUT.mkdir(parents=True, exist_ok=True)
S = requests.Session(); S.headers['User-Agent'] = 'paper-research-reader'
def cells(html): return [[re.sub(r'<[^>]+>', '', c).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)] for r in re.findall(r'<tr>(.*?)</tr>', html, re.S)]
lf = B / 'kr_list.parquet'
if not lf.exists():
    r = S.post('https://kind.krx.co.kr/investwarn/delcompany.do', data=dict(method='searchDelCompanySub', currentPageSize=100, pageIndex=1, orderMode=2,
        orderStat='D', searchType=13, isurCd='', isurNm='', forward='delcompany_down', fromDate='2009-01-01', toDate='2026-12-22', marketType=''), timeout=60)
    dead = pd.DataFrame([dict(code=c[2], name=c[1], dead=c[3], reason=c[4], market='', listed='') for c in cells(r.content.decode('euc-kr', 'replace')) if len(c) >= 5])
    r = S.get('https://kind.krx.co.kr/corpgeneral/corpList.do?method=download&searchType=13', timeout=60)
    rows = [c for c in cells(r.content.decode('euc-kr', 'replace')) if len(c) >= 6]; print(rows[0])
    live = pd.DataFrame([dict(code=next((v for v in c if re.fullmatch(r'[0-9A-Z]{6}', v)), ''), name=c[0], dead='', reason='', market=c[1],
        listed=next((v for v in c if re.fullmatch(r'\d{4}-\d\d-\d\d', v)), '')) for c in rows])
    pd.concat([dead, live]).to_parquet(lf); print('dead', len(dead), 'live', len(live), flush=True)
L = pd.read_parquet(lf).drop_duplicates('code', keep='last'); L = L[L.code != '']
n = e = 0
for i, c in enumerate(L.sample(frac=1, random_state=1).code):
    f = OUT / f'{c}.parquet'
    if f.exists(): continue
    try:
        r = S.get(f'https://api.finance.naver.com/siseJson.naver?symbol={c}&requestType=1&startTime=20081201&endTime=20261222&timeframe=day', timeout=40)
        rows = [json.loads(x) for x in re.findall(r'\["\d{8}"[^\]]*\]', r.text)]
        x = pd.DataFrame([r[:7] + [None] * (7 - len(r)) for r in rows], columns=['date', 'open', 'high', 'low', 'close', 'volume', 'frgn'])
        x['date'] = pd.to_datetime(x['date'])
        for k in x.columns[1:]: x[k] = pd.to_numeric(x[k], errors='coerce').astype('float32')
        x.to_parquet(f); n += 1; e += len(x) == 0
    except Exception as ex: print(c, str(ex)[:80], flush=True); time.sleep(10)
    if i % 200 == 0: print(i, len(L), 'got', n, 'empty', e, flush=True)
    time.sleep(0.5)
print('done', n, e)
