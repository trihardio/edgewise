"""The gate sold as a ladder: every day the gate is on, sell 1/21 and keep it 21 days (what an option seller really does; far less churn than on/off)."""
from gates import *
HB = {s: P[s].fillna(0) - P.rf - B[s].shift(1).fillna(0) * ex for s in INS}
def lad(w, s, n=21, cm=1.0):
    h = w.rolling(n).mean().shift(1).fillna(0); return h.shift(1).fillna(0) * HB[s] - cm * (h.diff().abs().fillna(0) * OC + (h * B[s]).diff().abs().fillna(0) * HC)
E3 = (("1991", "2005"), ("2006", "2018"), ("2019", "2026"))
if __name__ == "__main__":
    S = sigs(); n = 21; X = {}
    for k, w in S.items():
        for s in INS: X[(s,) + k] = lad(w, s, n)
        X[("BASKET",) + k] = sum(X[(s,) + k] for s in INS) / 5
    # comparison gates with one key only, no key, and crypto's rule (both high)
    for nm, w in {"always": pd.Series(1., P.index), "VIX high": (kv > .5) * 1., "VIX high term<1": ((kv > .5) & (term < 1)) * 1., "corr low": (KC["RC21"] < .5) * 1., "both high": ((kv > .5) & (KC["RC21"] > .5)) * 1., "both high term<1": ((kv > .5) & (KC["RC21"] > .5) & (term < 1)) * 1., "VIX low corr low": ((kv < .5) & (KC["RC21"] < .5)) * 1.,
                  "VIX low corr high": ((kv < .5) & (KC["RC21"] > .5)) * 1.}.items():
        x = sum(lad(w, s, n) for s in INS) / 5; print(f"{nm:20s}", [round(sr(x[a:b]), 2) for a, b in E3], "%/yr", [round(x[a:b].mean() * 25200, 2) for a, b in E3], "worst day", round(x["1991":].min() * 100, 1))
    X = pd.DataFrame(X).loc["1991":].astype("float32"); T = pd.DataFrame({k: [sr(X[k].loc[a:b]) for a, b in E3] for k in X}).T; T.columns = ["91-05", "06-18", "19-26"]
    print("versions", len(T), "above zero", (T > 0).mean().round(2).to_dict(), "median", T.median().round(2).to_dict(), "era corr", T.corr().round(2).values[np.triu_indices(3, 1)]); print(T.groupby(level=[0, 1, 2]).median().round(2).to_string())
    out, out10, pk = [], [], {}
    for y in range(1998, 2027):
        past = X.loc[:str(y - 1)]; q = (past.mean() / past.std() * 252 ** .5).where((past != 0).sum() > 250).sort_values(ascending=False); pk[y] = str(q.index[0]); out.append(X[q.index[0]].loc[str(y)]); out10.append(X[q.index[:20]].loc[str(y)].mean(axis=1))
    for nme, x in (("roll best", pd.concat(out)), ("roll top 20", pd.concat(out10))):
        print(nme, "Sharpe", round(sr(x), 2), "2006+", round(sr(x["2006":]), 2), "2019+", round(sr(x["2019":]), 2), "vol", round(x.std() * 1587, 1), "%/yr", round(x.mean() * 25200, 2), "worst day", round(x.min() * 100, 2)); print({int(a): round(float(b) * 100, 1) for a, b in x.groupby(x.index.year).sum().items()})
    print([pk[y] for y in range(1998, 2027, 4)]); pd.concat(out10).rename("ret").to_csv(H / "data/ladder_roll.csv")
    # random timing on the plain .5/.5 gate
    W = S[("RC21", "box", .5, .5, 0)].loc["1991":].to_numpy(); G = (sum(HB[s] for s in INS) / 5).loc["1991":].to_numpy(); g = np.random.default_rng(0); i6 = X.index.searchsorted(pd.Timestamp("2006-01-01")); N = len(W); ker = np.ones(n) / n
    def f(v):
        h = np.convolve(v, ker)[:N]; h = np.r_[0, 0, h[:-2]]; x = h * G - np.abs(np.diff(h, prepend=0)) * OC; return sr(x), sr(x[i6:])
    re = f(W); z = np.array([f(np.roll(W, g.integers(300, N - 300))) for _ in range(2000)]); print("plain gate, basket: Sharpe", np.round(re, 2), "random timing median", np.median(z, 0).round(2), "as good", (z >= np.array(re)).mean(0))
    T.reset_index().set_axis(["what", "corr", "kind", "a", "b", "term", "sh91_05", "sh06_18", "sh19_26"], axis=1).assign(step="ladder").to_csv(H / "data/trials_ladder.csv", index=False)
