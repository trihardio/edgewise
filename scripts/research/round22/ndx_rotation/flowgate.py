"""Fund flows as the gate: how much of Strongest Few to own by round 21's Crowd Clock (small investors' money in leveraged index funds; its yearly choice is already rolling). Known at night, traded the next day."""
from book import *
from final import atleast
c = pd.read_pickle(D.parents[2] / "round21/etf_flows/data/clock_w.pkl"); print(type(c), getattr(c, "shape", None)); c = c if isinstance(c, pd.Series) else c.iloc[:, 0]; c.index = pd.to_datetime(c.index); x = c.reindex(pd.to_datetime(days)).ffill().fillna(0).values; print("clock share by year", {y: round(float(x[yr == y].mean()), 2) for y in range(2014, 2027)}, "max", round(x.max(), 2))
W = np.load(D / "final_D.npz")["W"]; q = np.r_[0, 0, x[:-2]]; r, _, _ = trade(W); line("QQQ", qqq); line("Strongest Few", r); m = x[slice(*span(2014, 2026))]
S = pd.Series(x).rolling(5).mean().fillna(0).values
for lab, s in (("clock, at most 1", np.clip(x, 0, 1)), ("clock, 5-day average, at most 1", np.clip(S, 0, 1)), ("half always, half by the clock", .5 + .5 * np.clip(S, 0, 1)), ("off only when the crowd piles in", np.where(S < .35, .5, 1.))):
    s = np.round(s, 1); t, to, _ = trade(W, scale=s); line(lab, t, f"owned {s[span(2014, 2026)[0]:].mean():.2f} turnover {to:.1f}"); u = np.full(T, 0.); w = np.r_[0, s[:-1]]; u = w * qqq + (1 - w) * bil - COST * np.abs(np.diff(w, prepend=0)); line("   the same on QQQ", u)
log("fund-flow gate", 4, "Crowd Clock share as the size of Strongest Few", "see NOTES")
