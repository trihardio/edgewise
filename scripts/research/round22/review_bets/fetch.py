"""Own download from Kalshi's public API: every KXTRUEV market, its hourly quotes and its real trades. One request at a time."""
import datetime as dt, json, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
H = Path(__file__).resolve().parent / 'data'
A = 'https://api.elections.kalshi.com/trade-api/v2'


def get(p, **q):
    u = A + p + ('?' + urllib.parse.urlencode(q) if q else '')
    for k in range(6):
        try:
            time.sleep(0.12)
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'paper-research-reader'}), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504): raise
        except OSError: pass
        time.sleep(2 ** k)
    raise RuntimeError(u)


def pages(p, key, **q):
    out = []
    while True:
        r = get(p, **q); out += r.get(key) or []
        if not r.get('cursor'): return out
        q['cursor'] = r['cursor']


def save(o, f):
    t = H / (f + '.tmp'); t.write_text(json.dumps(o), encoding='utf-8'); t.rename(H / f)


ts = lambda s: int(dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp())
if __name__ == '__main__':
    what = sys.argv[1]; H.mkdir(exist_ok=True)
    if what == 'list':
        a = pages('/markets', 'markets', series_ticker='KXTRUEV', limit=1000)
        b = pages('/historical/markets', 'markets', series_ticker='KXTRUEV', limit=1000)
        d = {m['ticker']: dict(m, hist=False) for m in a}
        for m in b: d.setdefault(m['ticker'], dict(m, hist=True))
        save(list(d.values()), 'markets.json'); print(len(a), len(b), len(d))
    else:
        ms = json.loads((H / 'markets.json').read_text(encoding='utf-8')); f = H / f'{what}.json'
        done = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
        for i, m in enumerate(sorted(ms, key=lambda m: m['ticker'])):
            t = m['ticker']
            if t in done or m.get('status') == 'active': continue
            try:
                if what == 'candles':
                    p = f'/historical/markets/{t}/candlesticks' if m['hist'] else f'/series/KXTRUEV/markets/{t}/candlesticks'
                    done[t] = get(p, start_ts=ts(m['open_time']) - 3600, end_ts=ts(m['close_time']) + 3600, period_interval=60).get('candlesticks') or []
                else:
                    done[t] = pages('/historical/trades' if m['hist'] else '/markets/trades', 'trades', ticker=t, limit=1000)
            except urllib.error.HTTPError as e:
                print(t, e.code); done[t] = None
            if i % 300 == 0: save(done, f'{what}.json'); print(i, len(ms), flush=True)
        save(done, f'{what}.json'); print('done', len(done), sum(v is None for v in done.values()), sum(len(v or []) for v in done.values()))
