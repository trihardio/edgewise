"""USDA's monthly supply and demand table: do revisions of expected ending stocks keep moving the price? Release day t (08:30 or 12:00 ET), filled at the close of t+1."""
import numpy as np, pandas as pd, base as B, net
w = pd.read_parquet(net.D / "wasde.parquet"); P = w.pivot_table(index="d", columns=["item", "crop"], values=["prev", "now", "last"]); MAP = dict(CORN="CORN", SOYBEAN="SOYBEAN", SOYMEAL="SOYMEAL", SOYOIL="SOYOIL", WHEAT="WHEAT", REDWHEAT="WHEAT", COTTON2="COTTON", RICE="RICE", SUGAR11="SUGAR", OATIES="CORN")
b = B.book(list(MAP), "1995"); days = b.z.index
def known(d): x = d.copy(); return x.reindex(days.union(x.index)).ffill(limit=30).reindex(days)
end, pe, use, le = P["now"]["end"], P["prev"]["end"], P["now"]["use"], P["last"]["end"]; m = end.index.month
rev = np.log(end / pe); rev = rev.where(rev.abs() < 1.2); r1 = pd.DataFrame({k: rev[c] for k, c in MAP.items() if c in rev}); print(len(r1), r1.count().to_dict()); sc = r1.abs().expanding(12).mean().shift(1); z1 = (r1 / sc).clip(-3, 3)
print("does a revision carry on? month to month correlation", {c: round(r1[c].autocorr(1), 2) for c in r1}); s2u = pd.DataFrame({k: np.log(end[c] / use[c]) for k, c in MAP.items() if c in end and c in use}); chg = pd.DataFrame({k: np.log(end[c] / le[c]) for k, c in MAP.items() if c in end})
R = b.z.reindex(columns=r1.columns); S = {"revision, held to the next report": -known(z1), "revisions of 3 reports": -known(z1.rolling(3, min_periods=2).mean()), "revisions of 6 reports": -known(z1.rolling(6, min_periods=3).mean())}
d1 = R.reindex(days); ix = pd.Series(range(len(days)), days); dd = [x for x in z1.index if x in ix.index]; mv = d1.loc[dd].clip(-3, 3); zz = z1.loc[dd]; S["price disagrees with the revision: follow the price"] = known(mv.where(np.sign(mv) == np.sign(zz), 0)); S["price agrees with the revision"] = known(mv.where(np.sign(mv) == -np.sign(zz), 0)); S["price against revision: follow the table"] = known((-zz).where(np.sign(mv) == np.sign(zz), 0))
S["stocks to use low against own 5 years"] = -known(((s2u - s2u.rolling(60, min_periods=30).mean()) / s2u.rolling(60, min_periods=30).std()).clip(-2, 2)); S["stocks seen falling this season"] = -known((chg / chg.abs().expanding(24).mean().shift(1)).clip(-2, 2)); S["stocks to use low, against other crops"] = S["stocks to use low against own 5 years"].sub(S["stocks to use low against own 5 years"].mean(axis=1), axis=0)
rows = []
for k, f in S.items():
    f = f.reindex(columns=b.z.columns).where(b.live); Y = B.single(b, f); y = Y.mean(axis=1)["1996":]; B.log("wasde_table", k, y); rows.append((k, B.sr(B.single(b, f, gross=True).mean(axis=1)["1996":]), B.sr(y), B.sr(y[:"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":]), *[round(B.sr(Y[c]), 1) for c in MAP]))
print(pd.DataFrame(rows, columns=["signal", "gross", "net", "96-09", "10-17", "18-26"] + [c[:5] for c in MAP]).round(2).to_string(index=False))
