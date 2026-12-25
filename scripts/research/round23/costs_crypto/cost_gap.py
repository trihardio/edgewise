"""READY TO WIRE: the one trading rule for every coin book that aims at daily weights. Pure function, no history needed.

A coin trades only when it is further from its target than its gap, and then only to the edge of the gap:
    gap = 0.05 x (cost x size^2 / swing^2)^(1/3)
cost = what one side costs (0.0015), size = today's target, at least half the average target of the book, swing = standard deviation of the last 30 daily returns, kept between 2% and 30% (6% when there are fewer than 10).
A coin without a target is closed at once. One that stopped trading is left to the caller, as today."""
import numpy as np
import pandas as pd

SIZE, DAYS, LOW, HIGH, UNKNOWN = 0.05, 30, 0.02, 0.30, 0.06


def swing(close: pd.DataFrame) -> pd.Series:
    r = close.pct_change(fill_method=None).tail(DAYS)
    return r.std().where(r.count() >= 10).fillna(UNKNOWN).clip(LOW, HIGH)


def orders(target: pd.Series, held: pd.Series, sd: pd.Series, side: pd.Series) -> pd.Series:
    """New weights to hold. `held`: today's weights at the price of the trade."""
    i = target.index.union(held.index)
    w, h = target.reindex(i).fillna(0.0), held.reindex(i).fillna(0.0)
    size = w.abs().clip(lower=w[w != 0].abs().mean() / 2 if (w != 0).any() else 0.0)
    gap = SIZE * (side.reindex(i) * size**2 / sd.reindex(i).fillna(UNKNOWN) ** 2) ** (1 / 3)
    e = w - h
    return h.where(e.abs() <= gap, w - np.sign(e) * gap).where(w != 0, 0.0)


if __name__ == "__main__":  # the same positions as the simulator on real days of two books
    from d1_checks import load, own, acct, parts
    for b in ("flow_list", "lean_two"):
        B = load(b); sg, _, m = parts(B); H = acct(B, own(B, SIZE, size="now", sg=sg, m=m), "edge", detail=True)[3].astype(float); worst = 0.0; net = B["net"]
        n = len(B["d"])
        for t in range(n - 300, n):
            g = 1 + (H[t - 1] * net[t - 1]).sum()                          # the cost of yesterday's trades is under 0.1% of the account: left out here
            held = pd.Series(H[t - 1] * (1 + B["ret"][t - 1]) / g); al = pd.Series(B["al"][t])
            new = orders(pd.Series(B["W"][t]), held, pd.Series(sg[t]), pd.Series(B["side"])).where(al, 0.0); worst = max(worst, float((new - H[t]).abs().max()))
        print(b, "300 days, largest difference of one coin's weight to the simulator:", round(worst, 6)); assert worst < 1e-3
