"""Books from a weekly score: top K, a name stays while it ranks inside keep x K. plans() is shared by all score books."""
from lib import *
def plans(S, K, keep=2.0, every=1, col='score', only=None):
    plan, held = {}, []
    for n, (w, g) in enumerate(S.groupby('w')):
        if n % every: continue
        g = g.sort_values(col, ascending=False); ii = g.i.to_numpy(); rk = {i: r for r, i in enumerate(ii)}; stay = [i for i in held if rk.get(i, 10 ** 9) < keep * K]
        held = (stay + [i for i in ii[:int(keep * K) + K] if i not in set(stay)])[:K]; plan[int(g.t.iloc[0])] = held
    return plan
def market(P, amin, a20=None):
    """equal-weight index of the liquid list, close to close"""
    a = pd.DataFrame(np.array(P.A)).rolling(20, min_periods=5).median().shift(1).to_numpy('float32'); r = np.where(a >= amin, np.clip(np.nan_to_num(np.array(P.R)), -.9, 1), np.nan); return pd.Series(np.nanmean(r, 1), P.dates).fillna(0)
if __name__ == '__main__':
    mkt, amin, tag = sys.argv[1], float(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else ''; P = Panel(mkt); S = pd.read_parquet(D / f'score_{mkt}{tag}.parquet'); mk = market(P, amin); mk = mk[mk.index >= S.date.min()]
    print('equal-weight list', stats(mk), years(mk)); n = 0
    for K in (10, 20, 40):
        for keep in (2, 5):
            for ev in (1, 4):
                s = sim(P, plans(S, K, keep, ev), slots=K); n += 1; print(K, keep, ev, stats(s), years(s), flush=True)
    log(f'score book {mkt}{tag}', n)
