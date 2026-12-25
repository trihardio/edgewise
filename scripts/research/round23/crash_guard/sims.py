"""Both live simulators on my grid. flow_ret and lean_ret take fill-day weights (days x coins) and give daily returns of the book after costs."""
from cg import *
os.environ["DEC"] = "1"; _cwd = os.getcwd(); os.chdir(ROOT); sys.path.insert(0, str(RS / "round19/review_flowbook")); import rv; os.chdir(_cwd)
_p = str(RS / "round22/review_coin_books_2"); sys.path.insert(0, _p); import lib as L; sys.path.remove(_p); sys.modules.pop("lib")          # other folders have a lib.py too
_FI = rv.idx.tz_localize(None) + pd.Timedelta(days=1); _fr = DAYS.get_indexer(_FI); _fc = np.array([IX.get(c, -1) for c in rv.cols]); _lr = DAYS.get_indexer(L.days); _lc = np.array([IX.get(c, -1) for c in L.C])


def _back(W, r, c): o = np.zeros((len(r), len(c))); a, b = r >= 0, c >= 0; o[np.ix_(a, b)] = W[np.ix_(r[a], c[b])]; return o


def flow_ret(W, cost=1., start="2020-09-01", detail=False):
    f = rv.simulate(_back(W, _fr, _fc), start=start, cmult=cost); r = f.ret; r.index = r.index.tz_localize(None); f.index = r.index; return f[:"2026-11-30"] if detail else r[:"2026-11-30"]


def lean_ret(W, cost=1.):
    """round 22's own account: the no-trade band is picked each half-year from the past"""
    return L.roll_band(_back(W, _lr, _lc), cost=cost)[0][:"2026-11-30"]


def st(r): e = (1 + r).cumprod(); return dict(yr=round(100 * (e.iloc[-1] ** (365 / len(r)) - 1), 1), sr=round(r.mean() / r.std() * 365 ** .5, 2), dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1))
