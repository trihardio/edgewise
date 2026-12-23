"""Fresh proof for the Taiwan sales book: the second board (TPEx, 2012-2026) and the main board before 2012. Uses dl_mix's polite reader, hosts in turn. Resumes.
-> data/tw/opair_<month>.parquet, data/tw/ox_div.parquet, ox_cut.parquet, pair_ and rev_ files back to 2004, x_div0.parquet x_cut0.parquet (2004-2010)"""
import sys; sys.argv = ['x', '2004']; import dl_mix as m, pandas as pd, re
TW, num, get, END = m.TW, m.num, m.get, m.END
roc = lambda s: pd.to_datetime(s.astype(str).str.extract(r'(\d{2,3})/?(\d\d)/?(\d\d)').astype(float).set_axis(['year', 'month', 'day'], axis=1).assign(year=lambda q: q.year + 1911))
def oday(d):
    j = get(f'https://www.tpex.org.tw/www/zh-tw/afterTrading/otc?date={d:%Y/%m/%d}&type=EW&response=json', 2.5).json(); t = j.get('tables') or [{}]
    if not t[0].get('data') or t[0].get('date') != f'{d.year - 1911}/{d:%m/%d}': return None
    x = pd.DataFrame(t[0]['data']); f = [re.sub(r'\s|\(.*', '', c) for c in t[0]['fields']]; x = x.iloc[:, :len(f)]; x.columns = f; x = x[x['代號'].str.fullmatch(r'[1-9]\d{3}')]
    return pd.DataFrame(dict(date=d, code=x['代號'], name=x['名稱'], vol=num(x['成交股數']), val=num(x['成交金額']), open=num(x['開盤']), high=num(x['最高']), low=num(x['最低']), close=num(x['收盤']),
        chg=num(x['漲跌'].str.replace(' ', '')), bid=num(x['最後買價']), ask=num(x['最後賣價']), shares=num(x['發行股數'])))
def opair():
    for p in pd.period_range('2012-01', '2026-12', freq='M')[::-1]:
        f, fr = TW / f'opair_{p}.parquet', []
        if f.exists(): continue
        for d in pd.bdate_range(p.start_time + pd.Timedelta(days=10), min(p.end_time, END)):
            x = oday(d); yield
            if x is not None: fr.append(x)
            if len(fr) == 2: break
        if fr: m.save(pd.concat(fr), f)
        print('otc', p, [f'{x.date.iloc[0]:%d}' for x in fr], sum(map(len, fr)), flush=True)
def ox():
    for n, u in dict(div='exDailyQ', cut='revivt').items():
        if (TW / f'ox_{n}.parquet').exists(): continue
        out = []
        for y in range(2011, 2027):
            j = get(f'https://www.tpex.org.tw/www/zh-tw/bulletin/{u}?startDate={y}/01/01&endDate={y}/12/31&response=json', 3).json(); yield
            d = j['tables'][0].get('data') or []; print('ox', n, y, len(d), flush=True)
            if d: x = pd.DataFrame(d).iloc[:, :5]; x.columns = ['date', 'code', 'name', 'prev', 'ref']; out.append(x)
        x = pd.concat(out); x['date'] = roc(x.date); x['prev'], x['ref'] = num(x.prev), num(x.ref); m.save(x, TW / f'ox_{n}.parquet')
def x0():
    for n, u in dict(div='exRight/TWT49U', cut='reducation/TWTAUU').items():
        if (TW / f'x_{n}0.parquet').exists(): continue
        out = []
        for y in range(2004, 2011):
            j = get(f'https://www.twse.com.tw/rwd/zh/{u}?startDate={y}0101&endDate={y}1231&response=json', 3).json(); yield
            d = j.get('data') or []; print('x0', n, y, len(d), flush=True)
            if d: x = pd.DataFrame(d).iloc[:, :5]; x.columns = ['date', 'code', 'name', 'prev', 'ref']; out.append(x)
        if out: x = pd.concat(out); a = x.date.str.extract(r'(\d+)\D+(\d+)\D+(\d+)').astype(int); x['date'] = pd.to_datetime(dict(year=a[0] + 1911, month=a[1], day=a[2])); x['prev'], x['ref'] = num(x.prev), num(x.ref); m.save(x, TW / f'x_{n}0.parquet')
def main():
    yield from x0(); yield from m.twpx()
def tp():
    yield from ox(); yield from opair()
gen = dict(tw=main(), otc=tp(), rev=m.rev())
while gen:
    for k in list(gen):
        try: next(gen[k])
        except StopIteration: gen.pop(k); print(k, 'finished', flush=True)
