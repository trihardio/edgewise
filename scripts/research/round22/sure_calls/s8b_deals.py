"""Takeover calls as a book: equal slots, bought at the close of the session after the decision, held to the last print or 250 sessions, idle money in bills. Then who made the money."""
from core import *

sys.path.insert(0, str(RS / "round22/nasdaq_small"))
sys.path.insert(0, str(RS / "round20/us_text"))
import lib22 as L
import book22 as K

RC = {}


def book(x, n=10, cost=.0015, maxhold=250, stop=None):
    """x: j, e (filled at the close of session e), p. Each new deal gets 1/n of the account while money is free. The unexplained end costs half."""
    T, by = L.T, {e: g.sort_values("p", ascending=False) for e, g in x.groupby("e")}
    e0, pos, cash, eq = int(x.e.min()), {}, 1., 1.
    out, held = np.zeros(T), np.zeros(T)
    for t in range(e0, T):
        cash *= 1 + K.TB[t]
        for j in list(pos):
            if j not in RC:
                RC[j] = K.rcol(j)
            q = pos[j]
            q[0] *= 1 + RC[j][t]
            if t >= q[1] or t > L.LAST[j] or (stop and q[0] < q[2] * (1 - stop)):
                cash += q[0] * (1 - (cost if t <= L.LAST[j] else 0))
                del pos[j]
        v = cash + sum(q[0] for q in pos.values())
        if t in by:
            for g in by[t].itertuples():
                w = min(v / n, cash)
                if len(pos) < n and w > .2 * v / n and g.j not in pos:
                    pos[g.j] = [w * (1 - cost), t + maxhold, w]
                    cash -= w
        v = cash + sum(q[0] for q in pos.values())
        out[t] = v / eq - 1
        held[t] = 1 - cash / v
        eq = v
    return pd.Series(out, pd.DatetimeIndex(L.days))[e0:], held[e0:]


def stat(s, held):
    y = (1 + s).groupby(s.index.year).prod() - 1
    b = pd.Series(K.TB, pd.DatetimeIndex(L.days)).reindex(s.index)
    c = (1 + s).cumprod()
    spy = pd.Series(L.B["SPY"], pd.DatetimeIndex(L.days)).reindex(s.index)
    return f"{100 * (c.iloc[-1] ** (252 / len(s)) - 1):5.1f}% a year, over bills {100 * ((s - b).mean() * 252):5.1f}, Sharpe over bills {(s - b).mean() / s.std() * 252 ** .5:.2f}, fall {100 * (c / c.cummax() - 1).min():.1f}%, invested {100 * np.mean(held):.0f}%, with SPY {s.corr(spy):.2f} | " + " ".join(f"{k % 100}:{100 * v:.1f}" for k, v in y.items())


if __name__ == "__main__":
    d = pd.read_parquet(DATA / "s8.parquet")
    d["net"] = d.net.clip(-1, 1)
    keep = {}
    for lev, c in ((.8, 0.), (.9, 0.), (.95, 0.), (.8, .9)):
        out = []
        for y in range(2014, 2027):
            a, b = d[d.full & (d.end < pd.Timestamp(y, 1, 1))], d[d.t.dt.year == y]
            if len(a) >= 100 and len(b):
                out.append(b[b.p >= threshold(a.p.to_numpy(), a.hit.to_numpy(), a.block.to_numpy(), lev, c)])
        x = pd.concat(out).drop_duplicates(["j", "e"])
        f = x[x.full]
        if not len(f):
            continue
        print(f"\nasked {lev} {'proved' if c else 'average'}: {len(f)} deals, closed {100 * f.hit.mean():.1f}%, mean {100 * f.net.mean():.2f}, capped at 20% either way {100 * f.net.clip(-.2, .2).mean():.2f}, median {100 * f.net.median():.2f}, made money {100 * (f.net > 0).mean():.0f}%, lost 10%+ {100 * (f.net < -.1).mean():.1f}%, days {f.life.mean():.0f}")
        print(" best", f.nlargest(4, "net")[["tick", "e", "net", "hit"]].round(3).values.tolist())
        print(" worst", f.nsmallest(4, "net")[["tick", "e", "net", "hit"]].round(3).values.tolist())
        for n in (5, 10, 20):
            s, h = book(x, n)
            keep[f"{lev}_{c}_{n}"] = s
            print(f"  slots {n:2}", stat(s, h))
        s, h = book(x, 10, cost=.003)
        print("  slots 10, 2x costs", stat(s, h))
        s, h = book(x, 10, stop=.1)
        print("  slots 10, out when 10% down", stat(s, h))
    pd.DataFrame(keep).to_parquet(DATA / "s8b_books.parquet")
