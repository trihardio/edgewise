"""Japan (mujinzou.com, every listed stock a day), Taiwan main board (TWSE daily quotes) and Taiwan monthly sales (MOPS), one small request at a time,
hosts in turn so each site gets a long gap. Resumes from the files in data/jp and data/tw.   dl_mix.py <from year> jp:4 tw:1 rev:1  (turns each)"""
import io, re, sys, time, json, zipfile, pathlib, requests, pandas as pd
B = pathlib.Path(__file__).parent / 'data'; JP, TW = B / 'jp', B / 'tw'; [d.mkdir(parents=True, exist_ok=True) for d in (JP, TW)]
S = requests.Session(); S.headers['User-Agent'] = 'paper-research-reader'
END, Y0 = pd.Timestamp('2026-12-22'), sys.argv[1]
last, cost = {}, {}
def get(u, gap):
    host = u.split('/')[2]
    for k in range(8):
        time.sleep(max(0, gap - (time.time() - last.get(host, 0))))
        try:
            t = time.time(); r = S.get(u, timeout=40); last[host] = time.time(); c = cost.setdefault(host, [0, 0]); c[0] += 1; c[1] += last[host] - t
            if r.status_code in (200, 404): return r
            print(r.status_code, u[-60:], flush=True)
        except requests.RequestException as e: print(str(e)[:70], flush=True); last[host] = time.time()
        time.sleep(5 * (k + 1))
    raise SystemExit('gave up: ' + u)
num = lambda s: pd.to_numeric(s.astype(str).str.replace(',', ''), errors='coerce').astype('float64')
def save(x, f): x.to_parquet(str(f) + '.part'); pathlib.Path(str(f) + '.part').rename(f)
def months(): return pd.period_range(f'{Y0}-01', '2026-12', freq='M')[::-1]
def jp():
    for p in months():
        f, fr = JP / f'{p}.parquet', []
        if f.exists(): continue
        for d in pd.bdate_range(p.start_time, min(p.end_time, END)):
            m = f'{d:%y}_{d:%m}'
            u = f'k_data/{d:%Y}/{m}/' if d >= pd.Timestamp('2026-08-01') else f'd_data/{d:%Y}d/{m}d/'  # d_data stops in August 2026
            r = get(f'http://mujinzou.com/{u}T{d:%y%m%d}.zip', 0.3)
            if r.status_code == 200 and r.content[:2] == b'PK':
                z = zipfile.ZipFile(io.BytesIO(r.content)); t = z.read(z.namelist()[0]).decode('cp932', 'replace')
                fr.append(pd.DataFrame([(d, c[1], c[3], *c[4:10]) for c in (l.split(',') for l in t.splitlines()) if len(c) >= 10],
                    columns=['date', 'code', 'name', 'open', 'high', 'low', 'close', 'volume', 'mkt']))
            yield
        if fr:
            x = pd.concat(fr)
            for c in ('open', 'high', 'low', 'close', 'volume'): x[c] = pd.to_numeric(x[c], errors='coerce').astype('float32')
            save(x, f)
        print('jp', p, len(fr), sum(map(len, fr)), flush=True)
def twday(d, cache={}):
    j = get(f'https://www.twse.com.tw/rwd/zh/afterTrading/MI_INDEX?date={d:%Y%m%d}&type=ALLBUT0999&response=json', 2.5).json()
    t = [t for t in j.get('tables', []) if t.get('fields') and '證券代號' in t['fields'] and '收盤價' in t['fields']]
    if not t: return None
    x = pd.DataFrame(t[0]['data'], columns=t[0]['fields'])
    return pd.DataFrame(dict(date=d, code=x['證券代號'], name=x['證券名稱'], vol=num(x['成交股數']), val=num(x['成交金額']), open=num(x['開盤價']),
        high=num(x['最高價']), low=num(x['最低價']), close=num(x['收盤價']), sign=x['漲跌(+/-)'].str.replace(r'<[^>]+>', '', regex=True).str.strip(),
        chg=num(x['漲跌價差']), bid=num(x['最後揭示買價']), ask=num(x['最後揭示賣價']), pe=num(x['本益比'])))
def twpx():
    """two sessions a month: the first on or after the 11th (sales are all out by the 10th) and the next one, where the order fills"""
    for p in months():
        f, fr = TW / f'pair_{p}.parquet', []
        if f.exists(): continue
        for d in pd.bdate_range(p.start_time + pd.Timedelta(days=10), min(p.end_time, END)):
            x = twday(d); yield
            if x is not None: fr.append(x)
            if len(fr) == 2: break
        if fr: save(pd.concat(fr), f)
        print('tw', p, [f'{x.date.iloc[0]:%d}' for x in fr], sum(map(len, fr)), flush=True)
def rev():
    for p in pd.period_range(f'{Y0}-01', '2026-11', freq='M')[::-1]:
        for m in ('sii', 'otc'):
            f, out = TW / f'rev_{m}_{p}.parquet', []
            if f.exists(): continue
            for k in (0, 1) if p.year >= 2013 else ('',):
                r = get(f"https://mopsov.twse.com.tw/nas/t21/{m}/t21sc03_{p.year - 1911}_{p.month}{f'_{k}' if k != '' else ''}.html", 3)
                for row in re.findall(r"<tr align=right>(.*?)</tr>", r.content.decode('big5', 'replace'), re.S | re.I):
                    c = [re.sub(r'<[^>]+>', '', v).replace('&nbsp;', '').strip() for v in re.findall(r'<td[^>]*>(.*?)</td>', row, re.S | re.I)]
                    if len(c) >= 7 and re.fullmatch(r'\d{4}', c[0]): out.append(c[:10] + [''] * (10 - len(c)))
                yield
            x = pd.DataFrame(out, columns=['code', 'name', 'rev', 'rev_pm', 'rev_py', 'mom', 'yoy', 'ytd', 'ytd_py', 'ytd_yoy'])
            for c in x.columns[2:]: x[c] = num(x[c])
            x['period'] = str(p); save(x, f)
            print('rev', m, p, len(x), flush=True)
work = {k: ({'jp': jp, 'tw': twpx, 'rev': rev}[k](), int(v)) for k, v in (a.split(':') for a in sys.argv[2:])}; t0 = time.time(); n = 0  # Japan has most of the files, so more turns
while work:
    for k in list(work):
        for _ in range(work[k][1]):
            try: next(work[k][0]); n += 1
            except StopIteration: del work[k]; break
            if n % 50 == 0: print(f'{n} requests, {time.time() - t0:.0f} s', {h: (n, round(t / n, 1)) for h, (n, t) in cost.items()}, flush=True)
print('done')
