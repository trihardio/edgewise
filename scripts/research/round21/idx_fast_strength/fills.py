"""The vote account (round 20's vote.c, copied here) with its own fill prices, so a buy and a sale can happen at different moments of the day."""
from fs import *; import lib as _l
SO2 = D / "sim.so"
if not SO2.exists() or SO2.stat().st_mtime < max((ME / f).stat().st_mtime for f in ("sim.c", "vote.c")):
    subprocess.run(["cc", "-O3", "-ffp-contract=off", "-shared", "-fPIC", "-o", str(SO2), str(ME / "sim.c"), "-lm"], check=True)
LIB2 = ctypes.CDLL(str(SO2)); LIB2.runw.restype = ctypes.c_long
c_ = np.ascontiguousarray


def F(W, buy=None, sell=None, tb=1., ts=1., nobuy=None, nosell=None, start="2010-01-01", **k):
    """buy, sell = price arrays for session t (default the open); tb, ts = ticks lost a side (number or array)."""
    sv = {n: m(n) for n in ("O", "H", "L", "tick", "ara", "nosell")}; tk = np.asarray(sv["tick"]); o = np.asarray(sv["O"]); M = _l._m
    M["O"] = c_(o if buy is None else buy, "float32"); M["H"] = c_(o if sell is None else sell, "float32"); M["tick"] = c_(tk * tb, "float32"); M["L"] = c_(tk * ts, "float32")
    if nobuy is not None: M["ara"] = c_(nobuy, sv["ara"].dtype)
    if nosell is not None: M["nosell"] = c_(nosell, sv["nosell"].dtype)
    old = _l.LIB; _l.LIB = LIB2
    try: return run([], W=W, start=start, **{**KW, **k})
    finally: _l.LIB = old; M.update(sv)


def limits():
    """True where the close sat at the day's upper / lower limit, so a closing auction could not fill a buy / a sale. Bands by quoted price and date, approximate."""
    R = np.asarray(m("R")); C = m("C"); r = np.vstack([np.zeros((1, N), "float32"), C[1:] / C[:-1] - 1]); up = np.where(R <= 250, .34, np.where(R <= 5000, .245, .195)); d = IDX.values[:, None]; q = np.datetime64
    lo = np.where((d >= q("2020-03-10")) & (d < q("2023-06-05")), .065, np.where(((d >= q("2023-06-05")) & (d < q("2023-09-04"))) | (d >= q("2025-04-08")), .145, up)); one = np.asarray(m("H")) == np.asarray(m("L"))
    return (r >= up - .01) | (one & (r > .09)), (r <= -lo + .005) | (one & (r < -.065))
