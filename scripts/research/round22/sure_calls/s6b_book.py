"""Does refusing help a book that already runs? Small-Coin Carry of round 20 (own the coin, short the perpetual), same simulator, same money, same costs, with and without a gate:
a pair may only open when the model says '30 days of this pair end positive after all costs' and it is among the surest. Gate refit each January, cut set on earlier years' scores only.
Against it: gates that let through the same number of pairs a day at random."""
from core import *

sys.path.insert(0, str(RS / "round20/carry"))
import os

os.chdir(RS / "round20/carry")          # its loaders read data/ relative to themselves; nothing is written there
import eng as E

IDX, H30 = E.IDX, 30


def fwd(a, n):
    c = np.vstack([np.zeros((1, a.shape[1])), np.cumsum(np.nan_to_num(a), 0, dtype="f8")])
    out = np.full(a.shape, np.nan, "f4")
    out[:-n] = c[n:-1] - c[:-n - 1]
    return out


def back(a, n, how="mean", mp=None):
    r = pd.DataFrame(a).rolling(n, min_periods=mp or max(1, int(.7 * n)))
    return getattr(r, how)().shift(1).to_numpy("f4")


def arrays(part):
    """Round 20's roll.arrays() peaks at 1.25 GB. Here one pair of venues at a time, float32, and only what the part needs; the same pairs in the same order."""
    drop = ("up", "crash", "down", "stake", "real", "hit") if part == "model" else ("down", "crash", "real", "fund")
    parts = []
    for l in ("spot", "gs", "bs"):
        for v in ("bn", "by", "hl"):
            a = E.pairs([(l, v)], sqmin=5e5)
            parts.append({k: x.astype("f4") if isinstance(x, np.ndarray) and x.ndim == 2 and x.dtype == "f8" else x for k, x in a.items() if k not in drop})
        E._c.clear()
    out = {}
    for k in list(parts[0]):
        x = [q.pop(k) for q in parts]
        out[k] = x[0] if np.ndim(x[0]) == 0 else np.concatenate(x, axis=np.ndim(x[0]) - 1)
    return out


def books(A, ok):
    Pm = np.load(DATA / "s6b_p.npy")
    d = pd.read_parquet(DATA / "s6b_pos_30.parquet", columns=["end", "p"])
    yr = IDX.year.to_numpy()
    tb = E.tbill()
    V = ("bn", "by", "hl")
    pred = {n: E.lay(A, E.simple(V, n)) for n in (7, 14)}
    rng = np.random.default_rng(5)

    def gate(q):
        G = np.zeros(ok.shape, bool)
        for y in range(2022, 2027):
            old = d[d.end < pd.Timestamp(y, 1, 1)].p
            G[yr == y] = np.nan_to_num(Pm[yr == y], nan=-1) >= np.quantile(old, 1 - q)
        return G

    def st(x, a="2022-01-01"):
        x = x[a:"2026-12-21"]
        b = pd.Series(tb, IDX).reindex(x.index)
        c = (1 + x).cumprod()
        m = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1
        yy = (1 + x).groupby(x.index.year).prod() - 1
        return f"{100 * (c.iloc[-1] ** (365 / len(x)) - 1):5.1f}% a year, Sharpe over bills {(x - b).mean() / x.std() * 365 ** .5:5.2f}, fall {100 * (c / c.cummax() - 1).min():5.1f}, months up {100 * (m > 0).mean():3.0f}% | " + " ".join(f"{k % 100}:{100 * v:.1f}" for k, v in yy.items())

    base = A["ok"].copy()
    save = {}
    for n, slots, hold, gu in ((14, 10, 20, .05), (14, 10, 20, None), (7, 10, 20, .05), (14, 20, 20, .05)):
        for q in (None, .5, .3, .2, .1, .05):
            A["ok"] = base if q is None else base & gate(q)
            for k in (1., 2.):
                log = []
                x, dep, fo = E.run(A, pred[n], tb, "2022-01-01", "2026-12-21", slots=slots, hold=hold, leave=.5, swap=.02, gu=gu, k=k, log=log)
                tr = pd.DataFrame(log, columns="pair a b net w".split())
                print(f"s{n} slots {slots} gap exit {gu} gate {q} costs {k:.0f}x", st(x), f"| used {100 * dep.mean():.0f}% trades {len(tr)} won {100 * (tr.net > 0).mean():.0f}%", flush=True)
                save[f"s{n}_{slots}_{gu}_{q}_{k:.0f}"] = x
    print("\nrandom gates that let through as many pairs a day (s14, 10 slots, gap exit 5%)")
    for q in (.3, .1):
        G = base & gate(q)
        R = []
        for z in range(12):
            r = np.zeros_like(G)
            for t_ in np.flatnonzero(G.any(1)):
                c = np.flatnonzero(base[t_])
                r[t_, rng.choice(c, min(len(c), int(G[t_].sum())), False)] = True
            A["ok"] = r
            x, _, _ = E.run(A, pred[14], tb, "2022-01-01", "2026-12-21", slots=10, hold=20, leave=.5, swap=.02, gu=.05)
            R.append(100 * ((1 + x["2022-01-01":"2026-12-21"]).prod() ** (365 / len(x)) - 1))
        print(q, "mean", round(np.mean(R), 1), "best", round(np.max(R), 1))
    pd.DataFrame(save).to_parquet(DATA / "s6b_books.parquet")


if __name__ == "__main__":
    part = sys.argv[1]                  # "model" then "books": two jobs, each under 1 GB
    A = arrays(part)
    ok = A["ok"] & A["live"]
    if part == "books":
        books(A, ok)
        sys.exit()
    f, g = A["fund"], A["gain"]
    side = (A["cost"] + A["slip"]).astype("f4")
    net = fwd(g, H30) - 2 * side
    ti, ci = np.nonzero(ok)
    ch = np.log(np.clip(A["ratio"], 1e-3, 1e3)).astype("f4")
    F = {}
    for n in (1, 3, 7, 14, 30, 60):
        F[f"m{n}"] = back(f, n)[ti, ci]
    F["pos30"] = back((f > 0).astype("f4"), 30)[ti, ci]
    F["low30"] = back(f, 30, "min")[ti, ci]
    F["sd30"] = back(f, 30, "std")[ti, ci]
    F["gapsd"] = back(A["gap"], 30, "std")[ti, ci]
    F["gapmax"] = back(np.abs(A["gap"]), 30, "max")[ti, ci]
    F["gap"] = A["gap"][ti, ci]
    F["basis30"] = back(g - f, 30, "sum")[ti, ci]
    F["basissd"] = back(g - f, 30, "std")[ti, ci]
    F["v30"], F["r30"], F["r7"] = back(ch, 30, "std")[ti, ci], back(ch, 30, "sum")[ti, ci], back(ch, 7, "sum")[ti, ci]
    F["vol"] = np.log10(np.clip(A["vol"][ti, ci], 1, 1e12))
    F["side"] = side[ci]
    F["age"] = np.minimum(np.cumsum(A["live"], 0)[ti, ci], 700)
    X = np.column_stack(list(F.values())).astype("f4")
    names = list(F)
    del F, ch
    med7 = pd.Series(X[:, 2]).groupby(ti).transform("median").to_numpy("f4")
    X = np.column_stack([X, med7])
    names.append("market7")
    y0 = net[ti, ci]
    fin = np.isfinite(y0)
    t = pd.DatetimeIndex(IDX.tz_localize(None))[ti]
    print("pairs", ok.shape[1], "rows", len(ti), "facts", len(names), flush=True)
    p, imp = walk(X, (np.nan_to_num(y0) > 0).astype(int), t, t + pd.Timedelta(days=H30 + 1), 2021, seeds=2, min_leaf=300, fit=fin & (ti % 3 == 0))
    print("facts", pd.Series(imp, names).sort_values(ascending=False).index[:8].tolist())
    Pm = np.full(ok.shape, np.nan, "f4")
    Pm[ti, ci] = p
    d = pd.DataFrame(dict(t=t, end=t + pd.Timedelta(days=H30 + 1), p=p, hit=(y0 > 0).astype(float), net=y0 / A["cap"][ci], coin=A["coin"][ci], pair=A["name"][ci], block=ti // H30))[fin].dropna(subset=["p"])
    d = d.sort_values("p", ascending=False).drop_duplicates(["t", "coin"]).sort_values("t")
    d.to_parquet(DATA / "s6b_pos_30.parquet")
    np.save(DATA / "s6b_p.npy", Pm)
