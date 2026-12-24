"""The lab's own picks on its own panel, the tie at the end of 2008, and what the signal adds to a plain UVXY short."""
import sys; sys.dont_write_bytecode = True
from run2 import *
RS = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(RS / "round22/sure_calls")]
from s2f_cap import capped, SIG2
q = pd.read_parquet(RS / "round21/index_options/data/panel.parquet", columns=["spx", "VIX", "VIX3M", "rf", "vx"]); q.index = pd.to_datetime(q.index); q = q[q.vx.notna()]
v = pd.read_parquet(RS / "round21/index_options/data/volpx.parquet").reset_index(); v["Date"] = pd.to_datetime(v.Date); u = v[v.t == "UVXY"].set_index("Date")["Adj Close"].dropna().pct_change()
r = (np.maximum(1.5 * q.vx, -.95) - .0095 / 252).where(q.index <= "2011-10-04", u.reindex(q.index)).fillna(0); P = np.cumprod(1 + r.to_numpy()); rf = q.rf.fillna(0)
Rl = pd.DataFrame({k: capped(P, SIG2[s](q).fillna(False).to_numpy(), h, rf.to_numpy(), c) for k, (s, h, c) in zip(keys, itertools.product(SIG2, HS, CAPS))}, q.index); Rl.columns = range(75)
lab = pd.read_csv(RS / "round22/sure_calls/returns_after_a_scare.csv", index_col=0, parse_dates=True).ret


def pick(first="2006-07"):
    out, pk = [], {}
    for y in range(2009, 2027):
        h = Rl[first:f"{y-1}"].sub(rf[first:f"{y-1}"], axis=0); s = h.mean() / h.std(); pk[y] = s.idxmax(); out.append(Rl[pk[y]][str(y)])
        if y == 2009: print("  2008 top", [(keys[k], round(a * 252 ** .5, 6)) for k, a in s.nlargest(7).items()], "signal days of the winner", int(SIG2["VIX over 25, curve normal"](q)[:"2008"].sum()))
    return pd.concat(out), pk


c, pk = pick(); print("lab rerun: gap to its file", (c - lab).abs().max(), {y: "/".join(map(str, keys[k][1:])) + " " + keys[k][0] for y, k in pk.items()})
base, p, R, W = full(x); w = lambda k: pd.Series(W[:, k], x.index)
i9 = {keys[k][1:]: round(100 * ((1 + R[x.index.year == 2009, k]).prod() - 1), 1) for k in range(75) if keys[k][0] == "V25T"}; l9 = {keys[k][1:]: round(100 * ((1 + Rl[k]["2009"]).prod() - 1), 1) for k in range(75) if keys[k][0] == "V25T"}
print("2009 of VIX>25 normal curve, by hold and cap: mine", i9, "\n   lab", l9)
rest = base["2010":]; print("chain with 2009 left out", stats(rest, x), "| 2009 replaced by the 30% cap", stats(pd.concat([pd.Series(R[:, keys.index(("V25T", 63, .3))], x.index)["2009"], rest]), x))
rb = x.rf; sh1 = -(x.r.fillna(0) + .08 / 252) - .001 * x.r.fillna(0).abs(); mk = x.spy - rb; eq = pd.Series(R.mean(1), x.index); E = {"claim": base - rb.reindex(base.index), "equal parts of 75": (eq - rb)["2009":END]}


def ols(y, X):
    z = pd.concat([y, X], axis=1).dropna(); Y = z.iloc[:, 0].values; A = np.c_[np.ones(len(z)), z.iloc[:, 1:].values]; b = np.linalg.lstsq(A, Y, rcond=None)[0]; e = A * (Y - A @ b)[:, None]
    S = e.T @ e + sum((1 - l / 22) * (e[l:].T @ e[:-l] + e[:-l].T @ e[l:]) for l in range(1, 22)); i = np.linalg.inv(A.T @ A); return f"{b[0]*25200:.2f} a year t {b[0]/(i@S@i)[0,0]**.5:.2f} loads {b[1:].round(3)}"


for n, e in E.items():
    for a in ("2009", "2012"):
        print(n, a, "| beyond a plain UVXY short", ols(e[a:], sh1.rename("s")), "| beyond S&P", ols(e[a:], mk.rename("m")), "| both", ols(e[a:], pd.concat([sh1, mk], axis=1)))
print("equal parts since July 2006", stats(eq["2006-07":END], x), "2008", round(100 * ((1 + eq["2008"]).prod() - 1), 1), "2007", round(100 * ((1 + eq["2007"]).prod() - 1), 1), "| always-short at 1.9% since July 2006", stats((rb + .019 * sh1)["2006-07":END], x))
print("worst five days of the claim", (100 * base.nsmallest(5)).round(2).rename(lambda t: str(t.date())).to_dict(), "share of days with a short", round(100 * (np.abs(base - rb.reindex(base.index)) > 1e-9).mean()))
print("2x costs and borrow by year", years(full(x, cost=.002, borrow=.16)[0]))
base.rename("ret").to_csv(Path(__file__).parent / "returns_after_a_scare_rebuild.csv", index_label="date")
