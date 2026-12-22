"""First look: mean weekly-entry P&L of each structure (% of spot, after costs) by trend and by DVOL level."""
from eng import *
def feats(c):
    C = coin(c); s = pd.Series(C.S, C.ix); v = pd.Series(C.dv, C.ix); l = np.log(s)
    D = pd.DataFrame(index=C.ix); D["S"] = s; D["dv"] = v
    D["up"] = sum((s > s.rolling(n).mean()).astype(int) for n in (20, 50, 100)); D["mom28"] = s.pct_change(28)
    D["vpct"] = v.rolling(365, min_periods=90).rank(pct=True); D["rv7"] = l.diff().rolling(7).std() * 365 ** .5 * 100; D["rv30"] = l.diff().rolling(30).std() * 365 ** .5 * 100
    D["vrp"] = v - D.rv30; D["dv7"] = v / v.shift(7) - 1; return D
if __name__ == "__main__":
    O = []
    for c in ("BTC", "ETH"):
        D = feats(c); C = coin(c)
        for i, t in enumerate(C.ix):
            if t.dayofweek != 4 or t.year < 2021: continue
            for T in (7, 14, 28):
                for k, L in STR.items():
                    for h in ((False, True) if k in ("STD", "-STD", "C25", "P25", "IB50/10") else (False,)):
                        x = path(c, i, T, L, hedge=h)
                        if x is not None: O.append((c, t, T, k + ("h" if h else ""), x.sum() * 100, *D.loc[t, ["up", "vpct", "vrp", "mom28", "dv7"]]))
    O = pd.DataFrame(O, columns="c t T k pnl up vpct vrp mom28 dv7".split()); O.to_parquet(H / "data/cells.parquet"); print(len(O))
