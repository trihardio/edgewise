"""How to choose and weigh books each January: six ways, three menu sizes, two spreads over places, two pools. 2x costs."""
from lib import *
rows = []
for pool, P in (("real", REAL), ("all", ALL)):
    for how in ("sharpe", "erc", "minvar", "equal", "green", "growth"):
        for top in (8, 14, 24):
            for pm in (None, 5):
                if pool == "all" and (top != 14 or pm): continue
                x, W = go(P, how, top=top, place_max=pm); rows.append(dict(pool=pool, how=how, top=top, pm=pm or 0, n=np.mean([len(w) for w in W.values()])) | green(x, True))
t = pd.DataFrame(rows); t.to_csv(H / "data/e1.csv", index=False, float_format="%.3f"); t["score"] = t[["day", "week", "month"]].mean(axis=1)
c = ["pool", "how", "top", "pm", "n", "yr", "sr", "dd", "day", "bills", "week", "month", "wd", "rd", "rw", "rm", "years"]
print(t.sort_values("sr", ascending=False)[c].round(1).to_string(index=False)); print(t.groupby("how")[["yr", "sr", "day", "week", "month"]].mean().round(2)); print(t.groupby("pm")[["yr", "sr", "day", "week", "month"]].mean().round(2)); print(t.groupby("top")[["yr", "sr", "day", "week", "month"]].mean().round(2))
