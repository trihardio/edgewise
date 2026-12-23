"""Review rebuild, claim 2, step 1: upgrade events from the raw notice texts (Binance, Bybit). Own parser, written before opening the lab's."""
import glob
import html
import os
import re

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '../wildcard/data/')
DT = re.compile(r'(\d{4})[-/](\d{1,2})[-/](\d{1,2})\s*(?:at\s*)?,?\s*(\d{1,2}):(\d{2})\s*(AM|PM)?', re.I)


def to_ts(m):
    y, mo, d, h, mi, ap = m.groups()
    h = int(h)
    if ap and ap.upper() == 'PM' and h < 12:
        h += 12
    if ap and ap.upper() == 'AM' and h == 12:
        h = 0
    try:
        return pd.Timestamp(int(y), int(mo), int(d), h % 24, int(mi)) + pd.Timedelta(days=h // 24)
    except ValueError:
        return None


def binance():
    out, seen, stat = [], set(), dict(title=0, nobody=0, notime=0)
    for c in ('48', '49', '93', '157', '161'):
        for ln in open(D + f'notice/{c}.tsv', encoding='utf-8'):
            p = ln.rstrip('\n').split('\t')
            t = p[3]
            if p[2] in seen or not re.search(r'network upgrade|hard fork|mainnet', t, re.I) or re.search(r'complete[sd]?\b|completion|opens? (deposit|trading)|resum', t, re.I):
                continue
            seen.add(p[2])
            tk = [x for x in re.findall(r'\(([A-Z0-9]{2,12})\)', t) if not re.fullmatch(r'\d+', x)]
            if not tk:
                continue
            stat['title'] += 1
            f = D + f'notice/body/{p[2]}.txt'
            if not os.path.exists(f):
                stat['nobody'] += 1
                continue
            L = open(f, encoding='utf-8').read().split('\n')
            pub = pd.Timestamp(int(p[1]), unit='ms')
            b = html.unescape(' '.join(L[2:])).replace('|', ' ').replace('\xa0', ' ')
            b = re.sub(r'\s+', ' ', b)
            b = re.split(r'(?<![a-z] )(?:Please note|Note:|Notes:)', b)[0]
            best = None
            # the sentence that says when the upgrade itself happens; the deposit stop is a different, earlier hour
            for s in re.split(r'(?<=[.)])\s+(?=[A-Z])', b):
                m = list(DT.finditer(s))
                if m and re.search(r'(upgrade|hard fork|mainnet|swap|migration)', s, re.I) and re.search(r'take place|will support|occur|scheduled|happen|be (?:performed|executed|launched)|at (?:the )?\w* ?block|epoch|approximately|estimated', s, re.I):
                    best = (to_ts(m[-1]), 'suspend' in s and 'take place' not in s)
                    if 'take place' in s:
                        break
            if not best or best[0] is None:   # block height only: fall back on the last hour named (usually the deposit stop), flagged
                m = list(DT.finditer(b))
                best = (to_ts(m[-1]), True) if m else None
            if not best or best[0] is None:
                stat['notime'] += 1
                continue
            for k in dict.fromkeys(tk):
                out.append(('binance', k, pub, best[0], best[1], t))
    print(stat)
    return out


def bybit():
    M = {m: i + 1 for i, m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
    out, n = [], 0
    for f in glob.glob(D + 'bybit/up/*network-upgrade*.txt'):
        x = open(f, encoding='utf-8').read()
        L = x.split('\n')
        try:
            pub, title = L[0].split('\t')[:2]
        except ValueError:
            continue
        m = re.search(r'take place (?:on|at)?\s*(?:approximately )?([A-Z][a-z]{2})[a-z]*\.? (\d{1,2}),? (\d{4}),?\s*(?:at )?(\d{1,2}):?(\d{2})?\s*(AM|PM)?', x)
        m = m or re.search(r'([A-Z][a-z]{2})[a-z]* (\d{1,2}), (\d{4}),?\s*(?:at )?(\d{1,2}):?(\d{2})?\s*(AM|PM)', x)
        tk = re.findall(r'\(([A-Z0-9]{2,12})\)', title)
        if not m or not tk or m[1] not in M:
            n += 1
            continue
        mo, d, y, h, mi, ap = m.groups()
        h = int(h) % 12 + (12 if ap == 'PM' else 0) if ap else int(h)
        out.append(('bybit', tk[0], pd.Timestamp(int(pub), unit='ms'), pd.Timestamp(int(y), M[mo], int(d), h % 24, int(mi or 0)), False, title))
    print('bybit unread', n)
    return out


if __name__ == '__main__':
    e = pd.DataFrame(binance() + bybit(), columns='ven coin pub t sus title'.split())
    lead = (e.t - e['pub']) / pd.Timedelta('1h')
    print(len(e), 'lead hours by venue', lead.groupby(e.ven).describe().round(1).to_string())
    e['lead'] = lead
    e.to_parquet(os.path.join(HERE, 'data/up_ev.parquet'))
    k = (lead >= e.ven.map(dict(binance=2, bybit=1))) & (lead <= 45 * 24)
    print('kept', k.sum(), e[k].groupby(['ven', e['pub'].dt.year]).size().to_dict(), 'only the deposit stop known', int(e.sus[k].sum()))
    print(e[~k][['ven', 'coin', 'pub', 't', 'title']].sample(min(8, (~k).sum()), random_state=1).to_string(max_colwidth=60))
