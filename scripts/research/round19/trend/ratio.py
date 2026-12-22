"""Weight-based books on perps: trend on the alt/BTC ratio, on BTC, on the alt basket."""
from lab import *
M = Mkt("perp"); P = M.P; c, o = P["close"], P["open"]
RET = (o.shift(-1) / o - 1).fillna(c / o - 1).fillna(0); NET = (RET - P["fund"].fillna(0)).astype(np.float32)
SIDE = pd.Series(M.side, M.cols)
B, E_ = "binance:BTCUSDT", "binance:ETHUSDT"
def pnl(W, k=1.0):
    """W known at the close before; traded at the open of its own day."""
    W = W.shift(1).fillna(0); d = W.diff().abs().fillna(W.abs())
    return (W * NET).sum(axis=1) - k * (d * SIDE).sum(axis=1)
def basket(lo, hi, reb=7):
    U = (M.rank <= hi) & (M.rank > lo) & (M.age >= 30); U[B] = False; U[E_] = False
    w = U.astype(float).div(U.sum(axis=1).clip(lower=1), axis=0)
    return w.rolling(reb).mean().fillna(0).astype(np.float32)
def show(n, x, a="2020-07"):
    x = x[a:]; s = stat(x); print(f"{n:42}", {k: round(float(v), 2) for k, v in s.items()}, years(x)); return n, s, years(x)
if __name__ == "__main__":
    rows = []
    b1 = pd.DataFrame(0., M.idx, M.cols, np.float32); b1[B] = 1.
    show("BTC perp hold", pnl(b1))
    for lo, hi in ((0, 20), (0, 50), (20, 100), (50, 300)):
        A = basket(lo, hi); ai = pnl(A, 0); idx = (1 + ai.shift(1).fillna(0)).cumprod()      # index known at that day's open; use from the close
        bi = M.btc
        rows += [show(f"short alts {lo}-{hi}", pnl(-A)), show(f"BTC minus alts {lo}-{hi} (half/half)", pnl(.5 * b1 - .5 * A))]
        lr = np.log(idx / bi)
        for L in ((10, 20, 40), (30, 60, 120)):
            s = sum(np.sign(lr - lr.shift(n)) for n in L) / 3
            rows.append(show(f" ratio trend {lo}-{hi} {L} both", pnl((.5 * A - .5 * b1).mul(s, axis=0))))
            rows.append(show(f" ratio trend {lo}-{hi} {L} short alts", pnl((.5 * A - .5 * b1).mul(s.clip(upper=0), axis=0))))
            la = np.log(idx); s2 = sum(np.sign(la - la.shift(n)) for n in L) / 3
            rows.append(show(f" alt trend {lo}-{hi} {L} both", pnl(A.mul(s2, axis=0))))
            rows.append(show(f" alt trend {lo}-{hi} {L} short", pnl(A.mul(s2.clip(upper=0), axis=0))))
    log("ratio trend", rows)
