"""The rich end once more: how much crypto, how many positions per dollar, how much borrowed in the US; equal-dollar recipes, hedged books alone or with all books. Rolling at 2x costs, then the lives ahead."""
from e10_expect import *
rows = {}; HOW = ("half", "money")
for nm, pools in (("hedged", (HP,)), ("all + hedged", (HP, REAL))):
    for cc in (.35, .5):
        for g in ((2., 1.), (2., 1.5), (3., 1.), (3., 1.5), (3., 2.)):
            cap = dict(cr=cc, id=.35, us=.5); f = lambda y: pd.DataFrame([weights(R2, y, *menu(R2, y, p, t)[:2], h, g, cap).to_dict() for p in pools for t in T for h in HOW]).fillna(0).mean()
            W = {y: f(y) for y in range(2022, 2027)}; x = chain(R2, W, g); s = green(x, True); w = f(2027); w = w[w * money(w.index, g) > .002]; a = shape(w, g)
            for case in ("plan", "half"):
                l = lives(w, g, case, N=3000)
                if case == "plan": r = {k: s[k] for k in ("yr", "sr", "dd", "day", "week", "month", "wd", "years")} | {"crash": a["crash"], "p_yr": l["a year"], "p_fall": l["worst fall"], "half": l["half"], "down": l["down after 3y"]}
                else: r |= {"yr if half": l["a year"].split("/")[0], "half if half": l["half"]}
            rows[f"{nm} cr{100*cc:.0f} x{g[0]:.0f} us{g[1]}"] = r
t = pd.DataFrame(rows).T; t.to_csv(H / "data/e13.csv"); print(t.map(lambda v: v if isinstance(v, str) else round(v, 1)).to_string())
