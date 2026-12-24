"""Accounts made by averaging the January weights of a family of recipes, so that no single setting decides. Family: pools x weightings x menu sizes at one margin."""
import json
from lib import *
CR = pd.read_csv(H / "data/plan.csv", index_col=0).crash
WW = json.load(open(H / "data/recipes_w.json"))


def fam(pools, hows, tops, g, years=range(2022, 2027)):
    ks = [f"{p}|{h}|{t}|{g}" for p in pools for h in hows for t in tops]; GG = {"2": 2., "3": 3., "3+": (3., 1.5)}[g]
    return {y: pd.DataFrame([WW[k][str(y)] for k in ks if str(y) in WW[k]]).fillna(0).mean() for y in years}, GG


def shape(w, g):
    c = money(w.index, g); pl = PL[w.index]; m = (w * c).groupby(pl).sum(); cr = [n for n in w.index if pl[n] == "cr"]; loss = sum(w[n] * CR[n] for n in cr)
    return dict(books=int((w * c > .004).sum()), cr=100 * m.get("cr", 0), id=100 * m.get("id", 0), us=100 * m.get("us", 0), lev=float((w * pd.Series({n: G[n] if pl[n] == "cr" and n not in CARRY else 1. for n in w.index})).sum()), crash=100 * loss)


if __name__ == "__main__":
    ALLH, T = ("erc", "minvar", "half", "money"), (12, 24, 45); rows = {}
    for nm, a in {"hedged, all ways": (("hedged",), ALLH, T), "hedged, calm ways": (("hedged",), ("erc", "minvar"), T), "hedged, dollars": (("hedged",), ("half", "money"), T), "all, all ways": (("all",), ALLH, T), "all, calm ways": (("all",), ("erc", "minvar"), T),
                  "all, dollars": (("all",), ("half", "money"), T), "no IDX, all ways": (("no IDX",), ALLH, T), "three pools, all ways": (("all", "hedged", "no IDX"), ALLH, T), "all + hedged": (("all", "hedged"), ALLH, T)}.items():
        for g in ("2", "3", "3+"):
            W, GG = fam(*a, g); x = chain(R2, W, GG); s = green(x, True); rows[f"{nm} {g}"] = {k: s[k] for k in ("yr", "sr", "dd", "day", "week", "month", "wd", "wm", "rw", "rm", "years")} | {"yr1": green(chain(R1, W, GG))["yr"], "sr23": green(x["2023":])["sr"]} | shape(W[2026], GG)
    t = pd.DataFrame(rows).T; t.to_csv(H / "data/acc.csv"); print(t.map(lambda v: v if isinstance(v, str) else round(v, 1)).to_string())
