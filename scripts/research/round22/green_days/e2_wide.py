"""More books or fewer? Books a place, total number, caps by place, sameness limit, gross. 2x costs."""
from lib import *
rows = []
def add(tag, **k):
    x, W = go(REAL, **k); rows.append(dict(tag=tag, n=np.mean([len(w) for w in W.values()])) | green(x, True))
C35 = dict(cr=.35, id=.35, us=.4); EV = dict(cr=.4, id=.3, us=.4)
for pm in (1, 2, 3, 4, 6, 8, 12):
    for how in ("erc", "equal", "minvar", "sharpe"): add(f"{how} {pm} a place", how=how, top=3 * pm, place_max=pm)
for top in (18, 24, 30, 45): add(f"erc top{top}", how="erc", top=top)
for s in (.5, .6, .8, .95): add(f"erc 45 same {s}", how="erc", top=45, same=s)
for g in (1.3, 3.): add(f"erc 45 gross {g}", how="erc", top=45, gross=g)
for nm, c in (("35/35/40", C35), ("40/30/40", EV), ("60/30/60", dict(cr=.6, id=.3, us=.6)), ("50/20/50", dict(cr=.5, id=.2, us=.5)), ("no cap", dict(cr=1, id=1, us=1))): add(f"erc 45 caps {nm}", how="erc", top=45, cap=c); add(f"minvar 45 caps {nm}", how="minvar", top=45, cap=c)
t = pd.DataFrame(rows); t.to_csv(H / "data/e2.csv", index=False, float_format="%.3f")
print(t[["tag", "n", "yr", "sr", "dd", "day", "bills", "week", "month", "wd", "rd", "rw", "rm", "years"]].round(1).to_string(index=False))
