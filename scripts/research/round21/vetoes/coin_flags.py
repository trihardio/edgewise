"""Loser flags for coins -> data/coin_flags.parquet: kind, coin (bare symbol), d0 (UTC day at whose 24:00 the flag is known), n (days it lasts from d0)."""
import sys, re, pathlib, os, warnings
warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; RR = ME.parents[1]; R19, R20 = RR / "round19", RR / "round20"
bare = lambda s: re.sub(r"^(1000000|100000|10000|1000|1M)(?=[A-Z0-9])", "", re.sub(r"(USDT|USDC)$", "", str(s).split(":")[-1].split("#")[0]))
def rows(kind, coin, d0, n, w=1.): return pd.DataFrame(dict(kind=kind, coin=list(coin), d0=pd.DatetimeIndex(d0).tz_localize(None).normalize(), n=n, w=w))


def spells(kind, M):
    """bool day x coin table -> one event a run of days"""
    M = M.astype(bool); out = []
    for c in M:
        m = M[c]; g = (m != m.shift()).cumsum()[m]
        for _, x in g.groupby(g): out.append((c, x.index[0], len(x)))
    q = pd.DataFrame(out, columns=["coin", "d0", "n"]); return rows(kind, q.coin, q.d0, q.n.values)


if __name__ == "__main__":
    out = []
    e = pd.read_parquet(R20 / "review_insider_crypto/data/lab_events_hash_fixed.parquet"); print("post columns", list(e.columns), e.team.value_counts().to_dict(), {c: e[c].unique()[:4].tolist() for c in e.columns if c in ("side", "perp")})
    e["coin"] = e.coin.map(bare); t = e[e.team.astype(bool)]; o = e[~e.team.astype(bool)]; out += [rows("team", t.coin, t.t, 7), rows("team30", t.coin, t.t, 30), rows("whale", o.coin, o.t, 7)]
    b = sorted((R20 / "carry/data/borrow").glob("*.parquet")); T = {}
    for f in b: T[bare(f.stem)] = pd.read_parquet(f).lend.sort_index().resample("D").mean()
    T = pd.DataFrame(T); T.index = T.index.tz_localize(None); T = T.asfreq("D"); print("borrow days with a value", int(T.notna().sum().sum()), "over 100%", int((T > 1).sum().sum()), "by year", (T > 1).sum(axis=1).groupby(T.index.year).sum().to_dict()); [out.append(spells(k, (T > th).rolling(3, min_periods=1).max() > 0)) for k, th in (("borrow", 1), ("borrow50", .5), ("borrow200", 2))]
    os.chdir(R19 / "review_shorts"); sys.path.insert(0, str(R19 / "review_shorts")); import unl
    S, pub = unl.S, unl.pub; e0 = pd.Timestamp("2021-01-01"); i = np.arange((e0 - pd.Timestamp("1970-01-01")).days, (pd.Timestamp("2026-12-23") - pd.Timestamp("1970-01-01")).days); dd = pd.to_datetime(i, unit="D")
    for h, th in ((14, .03), (30, .05), (30, .20), (7, .02), (30, .03), (30, .10), (60, .10)):
        s0, s1 = S.reindex(i + 1).to_numpy(), S.reindex(i + 1 + h).to_numpy(); M = pd.DataFrame(np.where(s0 > 0, s1 / s0 - 1, 0) > th, dd, S.columns)
        for c in M: M.loc[i < pub.get(c, 10 ** 9), c] = False
        M.columns = [bare(c) for c in M]; M = M.loc[:, ~M.columns.duplicated()]; out.append(spells(f"unlock{h}d{int(th * 100)}", M))
    n = pd.read_parquet(R20 / "wildcard/data/notice_ev.parquet"); q = pd.read_csv(R20 / "statarb/data/coins.csv").symbol; n["coin"] = n.i.map(q).map(bare); n["t"] = pd.to_datetime(n.ms, unit="ms")
    for k, tg, w in (("binance watch list", "monitoring", 60), ("collateral cut", "coll_dn", 14), ("delist notice", "delist", 60), ("leverage cut", "lev", 14)): m = n[n.tag == tg]; out.append(rows(k, m.coin, m.t, w))
    n; print("notice columns", list(n.columns), n.head(2).to_string()[:400]); tc = [c for c in n.columns if "tag" in c][0]; print(n[tc].value_counts().to_dict())
    n.to_pickle(ME / "data/notice.pkl")
    F = pd.concat(out, ignore_index=True); F = F.drop_duplicates(["kind", "coin", "d0"]); F.to_parquet(ME / "data/coin_flags.parquet"); print(F.groupby("kind").agg(n=("coin", "size"), coins=("coin", "nunique"), a=("d0", "min"), b=("d0", "max"), days=("n", "sum")).to_string())
