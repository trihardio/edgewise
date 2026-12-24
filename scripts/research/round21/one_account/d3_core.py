"""Netting of the five daily books alone (exact trade lists), and which pairs of books cancel most."""
from engine import *
A = pd.DataFrame({b: ret(b) for b in PERP}).notna().astype(float); A = A.div(A.sum(axis=1), axis=0); QB = {b: trades(b)[0] for b in PERP}; f = lambda q: 100 * (np.abs(q) @ SIDE).sum() / ND * 365  # noqa: E731
d5 = [b for b in PERP if b in TB]; own = sum(f(QB[b]) for b in d5) / 5; net = f(sum(QB[b] for b in d5)) / 5; print("five daily books, equal money: cost", round(own, 2), "netted", round(net, 2), "saves", round(own - net, 2), "%/yr")
P = pd.DataFrame({a: {b: (f(QB[a]) + f(QB[b]) - f(QB[a] + QB[b])) / (f(QB[a]) + f(QB[b])) * 100 if a < b else np.nan for b in PERP} for a in PERP}).stack().sort_values(ascending=False); print("share of two books' cost that cancels, %:", {f"{b} + {a}": round(v, 1) for (b, a), v in P.head(8).items()}, "least", {f"{b} + {a}": round(v, 1) for (b, a), v in P.tail(3).items()})
