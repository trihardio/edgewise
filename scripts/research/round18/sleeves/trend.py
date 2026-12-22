"""Route A, design only: volatility-targeted trend on majors. Signal = mean sign of the return over three lookbacks.

Each coin is sized to an equal share of a 20% yearly volatility book (coin volatility = 30 days, capped at 1x gross for the
sleeve), traded at the next open, weights spread over 3 daily tranches. Costs and funding as the Flow Book.
"""
import numpy as np

import facts as X
import score as S

B, WF = X.flow_book()
fb, alt = B.pnl(WF)["2020-09":], S.alts(B)
c = B.P["close"]
vol = np.log(c).diff().rolling(30, min_periods=20).std() * np.sqrt(365)
rank = B.med.rank(axis=1, ascending=False)
SET = {"BTC+ETH": c.columns.isin(["binance:BTCUSDT", "binance:ETHUSDT"]) & c.notna(), "top10": rank <= 10, "top30": rank <= 30}
LB = {"fast 7/14/28": (7, 14, 28), "slow 28/60/120": (28, 60, 120)}


def weights(U, lbs, side, target=.20):
    s = sum(np.sign(c / c.shift(n) - 1) for n in lbs) / len(lbs)
    if side == "long/flat":
        s = s.clip(lower=0)
    U = U & s.notna() & vol.notna() & (B.F["age"] >= 30)
    n = U.sum(axis=1).clip(lower=1)
    # coins move together (rho about 0.6), so the book's volatility is about target x sqrt((1 + 0.6 (n - 1)) / n)
    w = (s * target / vol).where(U).div(n * np.sqrt((1 + .6 * (n - 1)) / n), axis=0).fillna(0)
    g = w.abs().sum(axis=1)
    return w.div(g.clip(lower=1), axis=0).rolling(3).mean().shift(1).fillna(0)


if __name__ == "__main__":
    rows = []
    for u, U in SET.items():
        for lb, L in LB.items():
            for side in ("long/short", "long/flat"):
                W = weights(U, L, side)
                rows.append(dict(name=f"{u} {lb} {side}", **S.judge(B.pnl(W)["2020-09":], fb, alt, B.pnl(W, 2)["2020-09":])))
    S.log(rows, "A trend")
    S.show(rows)
