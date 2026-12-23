"""Taiwan reference prices: ex-dividend and ex-rights (TWT49U), capital reductions (TWTAUU), par value changes (TWTB8U), a year a request -> data/tw/x_<name>.parquet"""
import requests, time, pathlib, pandas as pd
D = pathlib.Path(__file__).parent / 'data/tw'; S = requests.Session(); S.headers['User-Agent'] = 'paper-research-reader'; num = lambda s: pd.to_numeric(s.astype(str).str.replace(',', ''), errors='coerce')
for n, u in dict(div='exRight/TWT49U', cut='reducation/TWTAUU', par='change/TWTB8U').items():
    out = []
    for y in range(2011, 2027):
        for k in range(6):
            try: j = S.get(f'https://www.twse.com.tw/rwd/zh/{u}?startDate={y}0101&endDate={y}1231&response=json', timeout=60).json(); break
            except Exception as e: print(n, y, str(e)[:60], flush=True); time.sleep(10 * (k + 1))
        else: raise SystemExit('gave up')
        time.sleep(3); d = j.get('data') or []
        if d: x = pd.DataFrame(d).iloc[:, :5]; x.columns = ['date', 'code', 'name', 'prev', 'ref']; out.append(x)
        print(n, y, len(d), flush=True)
    x = pd.concat(out); a = x.date.str.extract(r'(\d+)\D+(\d+)\D+(\d+)').astype(int); x['date'] = pd.to_datetime(dict(year=a[0] + 1911, month=a[1], day=a[2])); x['prev'], x['ref'] = num(x.prev), num(x.ref); x.to_parquet(D / f'x_{n}.parquet')
