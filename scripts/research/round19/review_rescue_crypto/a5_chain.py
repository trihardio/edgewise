"""Rolling choice: each January the 10 best of 108 by past Sharpe; spot before July 2020, perp after; December 2026 on the fixed settings."""
import pickle
from eng import *
sp, pp = (pickle.load(open(H / f"data/grid_{k}.pkl", "rb")) for k in ("spot", "perp"))
J = pd.Timestamp("2020-07-01", tz="UTC"); vs = [k[:4] for k in pp if not k[4]]
def panel(bf): return pd.DataFrame({v: pd.concat([sp[(*v, False)][0][:J - pd.Timedelta(days=1)], pp[(*v, bf)][0][J:]]) for v in vs}).fillna(0)
def chain(R, top=10, y0=2019, last="2026-11-30"):
    out = []; pick = {}
    for y in range(y0, 2027):
        P = R[:f"{y - 1}-12-31"]; s = (P.mean() / P.std()).sort_values(ascending=False); pick[y] = list(s.index[:top]); out.append(R.loc[f"{y}-01-01":f"{y}-12-31", pick[y]].mean(axis=1))
    return pd.concat(out)[:last], pick
if __name__ == "__main__":
    lab = pd.read_csv(H.parent / "rescue_crypto/returns_failed_bounce.csv", index_col=0, parse_dates=True).ret.tz_localize("UTC"); print("lab file", stat(lab)); print("lab to Nov", stat(lab[:"2026-11-30"]))
    for bf in (False, True):
        R = panel(bf); c, pick = chain(R); nm = "btc funding" if bf else "free"
        full = pd.concat([c, pd.read_pickle(H / f"data/dec_{nm}.pkl")["2026-12"]]); full.to_pickle(H / f"data/chain_{nm}.pkl")
        k = pd.concat([full, lab], axis=1).dropna(); print(nm, "to Nov", stat(c)); print(nm, "with Dec", stat(full), "corr with lab %.3f" % k.corr().iloc[0, 1], "from 2020-07", stat(full[J:]))
        print("  all 108 averaged", stat(R["2019":"2026-11-30"].mean(axis=1)), "median Sharpe", round((R["2019":].mean() / R["2019":].std() * 365 ** .5).median(), 2))
        if not bf: print("\n".join(f"{y} " + " ".join("/".join(str(x) for x in v) for v in p[:4]) for y, p in pick.items()))
