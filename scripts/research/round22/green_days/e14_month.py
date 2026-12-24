"""January weights for every month instead: 24 recipes decided on the 1st of each month from January 2021 to January 2027, saved. Arg: name of the money rule."""
import sys, pickle
from e10_expect import *
RULE = {"calm": ((2., 1.), dict(cr=.5, id=.4, us=.5)), "rich": ((3., 1.5), dict(cr=.35, id=.35, us=.5)), "mid": ((3., 1.), dict(cr=.35, id=.35, us=.5))}


def one(R, d, g, cap, pools=("hedged", "all"), hows=ALLH, bad=()):
    """All recipes on day d, from days before d only."""
    Z = R.loc[:d - pd.Timedelta(days=1)]; o = {}                                  # 2100: menu and weights take everything they are given
    for pn in pools:
        for t in T:
            ns, ex, _ = menu(Z, 2100, [n for n in (HP if pn == "hedged" else REAL) if n not in bad], t)
            for h in hows:
                try: o[pn, t, h] = weights(Z, 2100, ns, ex, h, g, cap).to_dict() if ns else {}
                except ValueError: o[pn, t, h] = {}
    return o


if __name__ == "__main__":
    k = sys.argv[1]; g, cap = RULE[k]; out = {d: one(R2, d, g, cap) for d in pd.date_range("2021-01-01", "2027-01-01", freq="MS")}
    pickle.dump(out, open(H / f"data/monthly_{k}.pkl", "wb")); print(k, len(out), "months", {str(d)[:7]: max(len(w) for w in o.values()) for d, o in out.items() if d.month == 1})
