"""How much to own. The strongest names scaled by their own recent swings and by the state of the index; compared with the same gate on QQQ. Decided on the evening of t, done at the close of t+1, 0.05% a side on every change, idle money in bills."""
from sim import *
import grid
def gate(r, g, cost=COST):
    """r (T, offsets) sleeve, g (T,) or (T, offsets) wanted share known on the evening of t"""
    r = r[:, None] if r.ndim == 1 else r; g = np.broadcast_to(g[:, None] if g.ndim == 1 else g, r.shape); w = np.zeros_like(r); w[2:] = g[:-2]; ch = np.abs(np.diff(w, axis=0, prepend=0)); return w * r + (1 - w) * bil[:, None] - ch * cost
def voltgt(r, tgt, n, mx=1., band=.1):
    r = r[:, None] if r.ndim == 1 else r; v = pd.DataFrame(r).rolling(n, min_periods=n // 2).std().values * 252 ** .5; g = np.clip(np.nan_to_num(tgt / v, nan=0), 0, mx); o = np.zeros_like(g); cur = np.zeros(g.shape[1])
    for t in range(len(g)): m = np.abs(g[t] - cur) > band; cur = np.where(m, g[t], cur); o[t] = cur
    return o
QX = np.cumsum(np.log1p(qqq)); s = pd.Series(QX); mq = lambda n: (s > s.rolling(n).mean()).values
if __name__ == "__main__":
    SL = {"QQQ": qqq[:, None], "strong 10": run(grid.MOM, 10, 21, keep=20, offs=range(0, 21, 4)), "strong 5": run(grid.MOM, 5, 21, keep=10, how="scap", offs=range(0, 21, 4)), "wide 10": run(grid.W, 10, 21, keep=20, offs=range(0, 21, 4), start=2013)}
    G = {"always": lambda r: np.ones(T), "vol 20% 21d": lambda r: voltgt(r, .2, 21), "vol 15% 21d": lambda r: voltgt(r, .15, 21), "vol 25% 63d": lambda r: voltgt(r, .25, 63), "vol 20% 126d": lambda r: voltgt(r, .2, 126), "QQQ>200d": lambda r: mq(200).astype(float), "QQQ>100d": lambda r: mq(100).astype(float), "own>200d": lambda r: (np.cumsum(np.log1p(r), 0) > pd.DataFrame(np.cumsum(np.log1p(r), 0)).rolling(200).mean().values).astype(float), "vol20 and >200d": lambda r: voltgt(r, .2, 21) * mq(200)[:, None]}
    for n, r in SL.items():
        for k, g in G.items(): x = gate(r, g(r)); a, b = stats(x, *span(2013, 2019)), stats(x, *span(2020, 2026)); s_ = stats(x, *span(2013, 2026)); print(f"{n:10s} {k:16s} sh {a['sh']:.2f} {b['sh']:.2f} all {s_['sh']:.2f} cagr {s_['cagr']:.1f} dd {s_['dd']:.0f} over {a['over']:.1f} {b['over']:.1f} alpha {s_['alpha']:.1f} t {s_['t']:.1f}", flush=True)
    log("gates", 36, "4 sleeves x 9 gates", "see NOTES")
