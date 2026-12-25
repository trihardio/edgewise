"""China leads the West: score, book, and windows. The score is known at the Western close of day t (China closed hours earlier), filled at the close of t+1."""
from base import *
def score(cr, r, n=63, w=250, demean=False, fx=None, own=False, west=False):
    """Move in China less move in the West over n days, against its own usual size. fx: USDCNY daily log change, taken off China."""
    c = cr if fx is None else cr.sub(fx, axis=0); k = [a for a in c if a in r]; c = c[k]; d = c.sub(r[k]) if not own else c; d = -r[k].where(c.notna()) if west else d
    s = d.fillna(0).where(d.notna().rolling(10).max() > 0).rolling(n, min_periods=n * 3 // 4).sum()
    if demean: s = s - s.rolling(750, min_periods=250).mean()
    return (s / s.abs().rolling(w, min_periods=min(200, w * 3 // 5)).mean().shift(1)).clip(-2, 2)
def book(f, r, cost, smooth=10, lag=2):
    W = size(f, r[f.columns], smooth=smooth); return W, run(W, r, cost, 1, lag), run(W, r, cost, 2, lag)
WIN = (("2006", "2017"), ("2006", "2011"), ("2012", "2017"), ("2018", "2024-03"), ("2024-04", "2026"), ("2018", "2026"), ("2006", "2026"))
def show(nm, y, y2=None):
    y = live(y); print(f"{nm[:44]:44s}", *[f"{sr(y[a:b]):6.2f}" for a, b in WIN], f"| 2x {sr(y2[y.index[0]:]):5.2f}" if y2 is not None else "", flush=True)
def head(): print(" " * 44, *[f"{a[2:4]}-{b[2:4]:>3s}" for a, b in WIN])
LOG = H / "trials.csv"
def log(fam, nm, y, y2):
    if not LOG.exists(): LOG.write_text("family,version,start,sharpe_06_17,sharpe_18_24q1,sharpe_since_apr24,sharpe_all,sharpe_2x\n")
    k = f"{fam},{str(nm).replace(',', ';')},"
    if "\n" + k in LOG.read_text(): return
    y = live(y)
    with open(LOG, "a") as h: h.write(k + f"{y.index[0].date()},{sr(y[:'2017']):.3f},{sr(y['2018':'2024-03']):.3f},{sr(y['2024-04':]):.3f},{sr(y):.3f},{sr(y2[y.index[0]:]):.3f}\n")
def data():
    """cr: China named as in the West (11 goods and 5 metals); r, cost with the metals of London added at fund costs (0.15% a side)."""
    w, r, cost = west(); ix = r.index; cr = cn_all(ix); f = funds()[0].reindex(ix); r = r.copy(); c, h = cost[0].copy(), cost[1].copy()
    for a, b in METALS.items(): r[b] = f[b]; c[b] = .0015; h[b] = 0.
    ch = pd.DataFrame({b: cr[a] for a, b in (OLD11 | METALS).items()}); fx = np.log(usdcny().reindex(ix.union(usdcny().index)).ffill().reindex(ix)).diff().fillna(0)
    return ch, r, (c, h), fx, w
if __name__ == "__main__":
    ch, r, cost, fx, w = data(); o11 = list(OLD11.values()); met = list(METALS.values()); al = o11 + met; head()
    def go(nm, f): W, y, y2 = book(f, r, cost); show(nm, y, y2); log("lead", nm, y, y2); return W, y
    # round 22's own numbers use the contract panel only
    z = Z.cn_panel()["r"].reindex(r.index); c22 = pd.DataFrame({b: z[a] for a, b in OLD11.items()}); s = lambda d: d.rolling(63, min_periods=47).sum()
    d = s(c22 - r[o11]); go("round 22 as it was (0.72)", (d / d.abs().rolling(250, min_periods=150).mean().shift(1)).clip(-2, 2))
    for g, k in (("11 goods", o11), ("5 metals (never tested)", met), ("16 goods", al)):
        go(f"{g} China less West 63", score(ch[k], r)); go(f"{g}  yuan taken off", score(ch[k], r, fx=fx)); go(f"{g}  own usual level taken off", score(ch[k], r, fx=fx, demean=True)); go(f"{g}  China's own move 63", score(ch[k], r, own=True)); go(f"{g}  West's own move, reversed", score(ch[k], r, west=True))
    for n in (21, 42, 84, 126, 252): go(f"16 goods China less West {n}", score(ch[al], r, n))
