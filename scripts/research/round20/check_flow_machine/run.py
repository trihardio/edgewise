"""Flow Machine with the lab's own formulas and yearly choice (a10_blind.py t>2, a17_chain.py), on repaired positioning facts.

run.py zoo K N   all 68 facts' past books rebuilt, part K of N, against the lab's saved zoo_gross.parquet
run.py base      nothing hidden: must equal returns_flow_machine.csv
run.py mask      (a) the ten facts hidden on days the coin was not in that month's download list
run.py strict    (a2) also hidden in the first month after a coin enters the list
run.py drop      (b) the ten facts removed
"""
import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, "../../round19/flowbook")
from ml import *
from core import band, vol_target, g
from v2 import HOLDS
ME = Path(__file__).resolve().parent
LAB = HERE / "data"
TEN = ["oi7", "oi30", "oi_qv", "flow_oi7", "flow_oi28", "ls7", "ls_chg", "tta7", "ttp7", "smart7"]


def ten(P):
    """feats.py's ten facts that read the positioning files."""
    s = lambda x, n: x.rolling(n, min_periods=int(n * .8)).sum()  # noqa: E731
    m = lambda x, n: x.rolling(n, min_periods=max(1, int(n * .7))).mean()  # noqa: E731
    oi, oiv, ls, tta, ttp, sf = (P.fact(k) for k in ("oi_last", "oiv_last", "ls_mean", "tta_mean", "ttp_mean", "sf"))
    F = {"oi7": oi / oi.shift(7), "oi30": oi / oi.shift(30), "oi_qv": oiv / P.med, "flow_oi7": s(sf, 7) / m(oiv, 7), "flow_oi28": s(sf, 28) / m(oiv, 28),
         "ls7": m(ls, 7), "ls_chg": ls / m(ls, 30), "tta7": m(tta, 7), "ttp7": m(ttp, 7)}
    return F | {"smart7": np.log(F["ttp7"] / F["ls7"])}


def member(P, first=True):
    """The coin was in the download list of the day's month (ranked on the 30 days before it), and of the month before if not `first`."""
    mem = json.loads((ROOT / "data/cache/binance_vision/perp_members_100.json").read_text())
    ms = P.idx.strftime("%Y-%m")
    now = pd.DataFrame([[c.split(":")[1] in mem.get(m, ()) for c in P.cols] for m in ms.unique()], ms.unique(), P.cols)
    if not first:
        now &= now.shift(1, fill_value=False)
    return now.loc[ms].set_axis(P.idx)


def zoo(P, M, feats):
    Z = {}
    for c in feats:
        i = M.feats.index(c)
        S = M.wide(M.X[:, i]).where(M.wide(M.L[c].to_numpy()).notna())
        Z[c] = pnl(P, sum(hold(fifths(P, S.where(P.uni(t))), 10) for t in (40, 80)) / 2, 0)
    return pd.DataFrame(Z)


def chain(P, M, Zg):
    T, picks = pd.DataFrame(0., P.idx, P.cols), {}
    for y in range(2022, 2027):
        past = Zg[str(START.date()):f"{y - 1}-12-31"]
        past = past.where(past != 0)
        t = (past.mean() / past.std() * np.sqrt(past.notna().sum())).where(past.notna().sum() > 180).dropna()
        k_ = t[t.abs() > 2].sort_values(key=abs, ascending=False)
        picks[y] = k_
        X = (M.X[:, [M.feats.index(k) for k in k_.index]] @ np.sign(k_).to_numpy()).astype(np.float32)
        a = P.idx.searchsorted(pd.Timestamp(f"{y}-01-01", tz="UTC"))
        S = M.wide(X).iloc[max(0, a - 25):a + 366].reindex(P.idx)
        Ty = sum(fifths(P, S.where(P.uni(top)), q) for q in (.1, .2, .3) for top in (40, 80, 100)) / 9
        Ty = sum(w * hold(Ty, H) for H, w in HOLDS.items())
        sl = slice(a - 1, min(a + 365 if y % 4 else a + 366, len(P.idx)) - 1 if y < 2026 else None)
        T.iloc[sl] = Ty.iloc[sl].to_numpy()
    return T, picks


def layered(P, X):
    """a17_chain: the layer is judged on the old live book's past, which reads only buying and funding, so no repair changes it."""
    Q, live = (pd.read_parquet(LAB / f).astype(float) for f in ("T_trend.parquet", "base_T.parquet"))
    f = lambda Y: band(P, vol_target(P, Y), .002)  # noqa: E731
    LAY = {"none": lambda Y: Y, "trend": lambda Y: Y + Q, "vt": f, "trend+vt": lambda Y: f(Y + Q)}
    H = {k: pnl(P, fn(live)) for k, fn in LAY.items()}
    ch = {y: max(H, key=lambda k: g(H[k]["2020-09":f"{y - 1}-12-31"])) for y in range(2022, 2027)}
    D = {k: LAY[k](X) for k in set(ch.values())}
    at = lambda y: P.idx.searchsorted(pd.Timestamp(f"{y}-01-01", tz="UTC")) - 1  # noqa: E731
    return pd.concat([D[ch[y]].iloc[at(y):at(y + 1) if y < 2026 else None] for y in ch]).reindex(P.idx).fillna(0), ch


def main(mode):
    P = Panel()
    M = ML(P)
    M.X = M.X.copy()
    saved = pd.read_parquet(LAB / "zoo_gross.parquet")
    if mode == "zoo":
        k, n = int(sys.argv[2]), int(sys.argv[3])
        Z = zoo(P, M, M.feats[k::n])
        print(len(M.feats), "facts; part", k, "max gap to the lab's saved past books", float((Z - saved[Z.columns]).abs().max().max()))
        return
    Zg = saved.copy()
    if mode == "drop":
        Zg = Zg.drop(columns=TEN)
    else:
        u = P.uni(100) & P.taker.rolling(7, min_periods=5).mean().notna()
        ok = u if mode == "base" else u & member(P, first=mode == "mask")
        ii, jj = M.d, M.L.s.to_numpy().astype(int)
        for k, x in ten(P).items():
            v = pct(x.replace([np.inf, -np.inf], np.nan), ok).to_numpy()[ii, jj].astype(np.float32)
            if mode == "base":
                old = M.L[k].to_numpy()
                assert (np.isnan(v) == np.isnan(old)).all() and np.nanmax(np.abs(v - old)) < 1e-6, k   # my ten formulas are the lab's
            M.L[k] = v
            M.X[:, M.feats.index(k)] = np.nan_to_num(v)
        Zg[TEN] = zoo(P, M, TEN)
        print("values hidden, share of the top-100 coin-days:", round(float((u & ~ok)["2022":"2026-10"].sum().sum() / u["2022":"2026-10"].sum().sum()), 3))
        print("past books of the ten, Sharpe before costs from 2021-12:", {k: (round(float(g(saved[k]['2022':])), 2), round(float(g(Zg[k]['2022':])), 2)) for k in TEN})
    T, picks = chain(P, M, Zg)
    for y, k in picks.items():
        in_ = [("+" if k[c] > 0 else "-") + c for c in k.index if c in TEN]
        print(y, len(k), "facts kept, of the ten:", len(in_), " ".join(in_))
    W, ch = layered(P, T)
    print("layer", ch)
    line(mode + " alone", pnl(P, T), None, "2022")
    x = pnl(P, W)["2022":].rename("ret").rename_axis("date")
    line(mode + " layer by year", x, None, "2022")
    line("  2x costs", pnl(P, W, 2), None, "2022")
    print("  by year", {int(y): round(float(v) * 100, 1) for y, v in ((1 + x).groupby(x.index.year).prod() - 1).items()})
    x.to_csv(ME / f"data/returns_flow_machine_{mode}.csv")
    pnl(P, T)["2022":].rename("ret").rename_axis("date").to_csv(ME / f"data/returns_alone_{mode}.csv")
    T.astype(np.float32).to_parquet(ME / f"data/T_{mode}.parquet")
    lab = pd.read_csv(HERE / "returns_flow_machine.csv", index_col=0, parse_dates=True).ret
    d = x.to_numpy() - lab["2022":].to_numpy()
    print("  against the lab's file: max daily gap %.1e, corr %.4f, mean gap a year %+.2f%%, t of the gap %.2f" % (
        np.abs(d).max(), np.corrcoef(x, lab["2022":])[0, 1], d.mean() * 36500, d.mean() / d.std() * len(d) ** .5 if d.std() else 0))


main(sys.argv[1])
