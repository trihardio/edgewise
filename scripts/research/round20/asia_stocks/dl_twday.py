"""Taiwan main board, every session (TWSE), newest month first -> data/tw/day_<month>.parquet. Needed for daily returns and drawdown of the sales book. Resumes."""
import sys; sys.argv = ['x', '2012']; import dl_mix as m, pandas as pd
for p in m.months():
    f, fr = m.TW / f'day_{p}.parquet', []
    if f.exists(): continue
    for d in pd.bdate_range(p.start_time, min(p.end_time, m.END)):
        x = m.twday(d)
        if x is not None: fr.append(x[x.code.str.fullmatch(r'[1-9]\d{3}')].drop(columns=['name', 'pe', 'bid', 'ask']))
    if fr: m.save(pd.concat(fr), f)
    print(p, len(fr), flush=True)
