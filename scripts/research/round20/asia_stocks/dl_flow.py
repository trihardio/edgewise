"""Net shares bought by foreigners and by local funds (investment trusts), main board: the month before the signal, and the last full week before it. TWSE monthly and weekly
reports, since 2012. -> data/tw/flow_<month>.parquet with columns code, f_m, t_m (month before), f_w, t_w (last full week that ended before the 11th). Resumes."""
import sys; sys.argv = ['x', '2012']; import dl_mix as m, pandas as pd
def rep(u, d):
    j = m.get(f'https://www.twse.com.tw/rwd/zh/fund/{u}?date={d:%Y%m%d}&selectType=ALLBUT0999&response=json', 3).json()
    if not j.get('data'): print(u, d.date(), j.get('stat', '')[:40], flush=True); return None
    x = pd.DataFrame(j['data'], columns=j['fields']); f = next(c for c in x if ('外陸資買賣超' in c or '外資買賣超' in c)); t = next(c for c in x if c.startswith('投信買賣超')); x = x.assign(code=x['證券代號'].str.strip())
    return pd.DataFrame(dict(code=x.code, f=m.num(x[f]), t=m.num(x[t]))).query("code.str.fullmatch('[1-9][0-9]{3}')", engine='python').set_index('code')
for p in pd.period_range('2012-06', '2026-12', freq='M')[::-1]:
    f = m.TW / f'flow_{p}.parquet'
    if f.exists(): continue
    a = rep('TWT47U', (p - 1).start_time); w = p.start_time + pd.Timedelta(days=9); w -= pd.Timedelta(days=(w.weekday() - 4) % 7); b = rep('TWT54U', w - pd.Timedelta(days=4))  # the week whose Friday is on or before the 10th
    if a is None: continue
    x = a.rename(columns=dict(f='f_m', t='t_m')); x = x.join(b.rename(columns=dict(f='f_w', t='t_w')), how='outer') if b is not None else x.assign(f_w=float('nan'), t_w=float('nan')); m.save(x.reset_index(), f); print(p, len(x), flush=True)
print('done')
