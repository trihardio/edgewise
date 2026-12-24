"""Two-key gates on Cboe option-selling indexes, delta-hedged with the S&P 500. Rolling choice each January, random-timing check, yearly table.
Signal at close t, traded at close t+1, first earns on t+2. Costs: 5 bps of notional a side on the options, 1 bp on every hedge change."""
import itertools, sys
from panel import *
P = pd.read_parquet(H / "data/panel.parquet"); ex = P.spx - P.rf
INS = ["BXMD", "CNDR", "BFLY", "CMBO", "PUTY"]; OC, HC = .0005, .0001
kv = pct(P.VIX); KC = {"RC21": pct(P.RC21), "RC63": pct(P.RC63)}; term = (P.VIX / P.VIX3M).fillna(P.VIX / P.VIX.rolling(63).mean())
B = {s: ((P[s] - P.rf).rolling(252).cov(ex) / ex.rolling(252).var()).shift(1).clip(0, 1.2).fillna(0) for s in INS}
def pnl(w, s, cm=1.0):
    """w: units of option index wanted at close t; returns excess over cash, 1 unit = 1x notional."""
    h = w.shift(1).fillna(0); g = h.shift(1).fillna(0) * (P[s].fillna(0) - P.rf - B[s].shift(1).fillna(0) * ex)
    return g - cm * (h.diff().abs().fillna(0) * OC + (h * B[s]).diff().abs().fillna(0) * HC)
def sigs():
    S = {}
    for c, tv, tc, tg in itertools.product(KC, (.4, .5, .6, .7), (.3, .4, .5, .6), (0, 1)):
        S[(c, "box", tv, tc, tg)] = ((kv > tv) & (KC[c] < tc) & ((term < 1) if tg else True)).astype(float)
    for c, th, tg in itertools.product(KC, (0, .1, .2, .3, .4), (0, 1)):
        S[(c, "gap", th, 0, tg)] = ((kv - KC[c] > th) & ((term < 1) if tg else True)).astype(float)
    return S
def sr(x): return x.mean() / x.std() * 252 ** .5
if __name__ == "__main__":
    S = sigs(); X = pd.DataFrame({(s,) + k: pnl(w, s) for s in INS for k, w in S.items()}).loc["1991":].astype("float32"); print("versions", X.shape[1])
    BAS = pd.concat({("BASKET",) + k: sum(X[(s,) + k] for s in INS) / len(INS) for k in S}, axis=1); X = pd.concat([X, BAS], axis=1)
    X2 = {}
    def eras(x): return [round(float(sr(x.loc[a:b])), 2) for a, b in (("1991", "2005"), ("2006", "2018"), ("2019", "2026"))]
    T = pd.DataFrame({k: eras(X[k]) for k in X}).T; T.columns = ["91-05", "06-18", "19-26"]; print("share of versions above zero", (T > 0).mean().round(2).to_dict()); print("median", T.median().round(2).to_dict())
    print("always on", {s: eras(pnl(pd.Series(1., P.index), s)) for s in INS})
    print(T.groupby(level=[0, 1, 2]).median().round(2).to_string()); print("corr of version Sharpe across eras", T.corr().round(2).values[np.triu_indices(3, 1)])
    # rolling: best past Sharpe (at least 250 active days), one version a year; and the mean of the best ten
    out, out10, pk = [], [], {}
    for y in range(1998, 2027):
        past = X.loc[:str(y - 1)]; q = (past.mean() / past.std() * 252 ** .5).where((past != 0).sum() > 250).sort_values(ascending=False); pk[y] = q.index[0]
        out.append(X[q.index[0]].loc[str(y)]); z = X[q.index[:10]].loc[str(y)]; out10.append(z.mean(axis=1))
    r, r10 = pd.concat(out), pd.concat(out10)
    for n, x in (("roll best", r), ("roll top ten", r10)):
        print(n, "Sharpe", round(sr(x), 2), "since 2006", round(sr(x["2006":]), 2), "since 2019", round(sr(x["2019":]), 2), "vol", round(x.std() * 1587, 1), "%/yr", round(x.mean() * 25200, 2), "worst day", round(x.min() * 100, 2)); print((x.groupby(x.index.year).sum() * 100).round(1).to_dict())
    print(list(pk.items())[::4])
    r10.rename("ret").to_csv(H / "data/gates_roll.csv")
    # random timing: the same gate shifted in time by a random number of days, basket, gap .2
    k = ("RC21", "box", .5, .5, 0); w = S[k].loc["1991":]; g = np.random.default_rng(0); real = [sr(sum(pnl(S[k], s) for s in INS).loc[a:]) for a in ("1991", "2006")]; f = []
    G = sum((P[s].fillna(0) - P.rf - B[s].shift(1).fillna(0) * ex) for s in INS).loc["1991":].to_numpy(); W = w.to_numpy(); n = len(W); i6 = P.loc["1991":].index.searchsorted(pd.Timestamp("2006-01-01"))
    for _ in range(2000):
        v = np.roll(W, g.integers(300, n - 300)); h = np.r_[0, 0, v[:-2]]; c = np.abs(np.diff(h, prepend=0)) * OC * 5; x = h * G - c; f.append((sr(x), sr(x[i6:])))
    f = np.array(f); print("box .5/.5 basket Sharpe since 1991, 2006:", np.round(real, 2), "share of random timings as good", [(f[:, j] >= real[j]).mean() for j in (0, 1)], "median", np.median(f, 0).round(2)); print("on share", round(W.mean(), 2), "episodes", int((np.diff(W) > 0).sum()))
    pd.DataFrame({"version": [str(c) for c in X], **{c: T[c].values for c in T}}).assign(step="gates").to_csv(H / "data/trials_gates.csv", index=False)
