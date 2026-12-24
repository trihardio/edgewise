"""The rich end: equal dollars, no quiet books, more crypto positions per dollar of margin, and what carry, IDX, US, hedged and netted books each do. 2x costs, then 1x."""
from lib import *
rows = []; NC = [n for n in REAL if n not in CARRY]
def add(tag, pool=REAL, **k):
    x, W = go(pool, **k); g = green(x, True); x1 = chain(R1, W, k.get("gross", 2.)); g1 = green(x1); rows.append(dict(tag=tag, n=np.mean([len(w) for w in W.values()])) | g | dict(yr1=g1["yr"], sr1=g1["sr"], day1=g1["day"], week1=g1["week"], month1=g1["month"])); return x, W
for g in (2., 3.):
    for how in ("erc", "equal", "half", "money"):
        for top in (12, 24, 45): add(f"{how} {top} gross {g:.0f}", how=how, top=top, gross=g)
    for f in (.05, .08, .12):
        for how in ("erc", "half", "money"): add(f"{how} 45 g{g:.0f} swings>{100*f:.0f}", how=how, top=45, gross=g, floor=f)
for nm, P in (("all books", REAL), ("no carry", NC), ("no hedged books", [n for n in REAL if n not in HEDGED]), ("hedged only", [n for n in REAL if n in HEDGED]), ("hedged, no carry", [n for n in REAL if n in HEDGED and n not in CARRY]), ("no fasth", [n for n in REAL if n != "fasth"]),
              ("no netted account", [n for n in REAL if n != "shared"]), ("netted, no parts", [n for n in REAL if n not in ("flow1", "flow2", "flowv", "listing1", "listing2", "unlock", "picker")]), ("no IDX", [n for n in REAL if PL[n] != "id"]), ("no US", [n for n in REAL if PL[n] != "us"]), ("no crypto", [n for n in REAL if PL[n] != "cr"]), ("with TW, grains", [n for n in ALL if n not in BAD | SOLD | LADDER]), ("with option sellers", REAL + sorted(SOLD)), ("with crash ladders", REAL + sorted(LADDER))):
    for g in (2., 3.): add(f"pool {nm} g{g:.0f}", P, how="erc", top=45, gross=g)
t = pd.DataFrame(rows); t.to_csv(H / "data/e4.csv", index=False, float_format="%.3f")
print(t[["tag", "n", "yr", "sr", "dd", "day", "week", "month", "wd", "wm", "rw", "rm", "years", "yr1", "sr1", "day1", "week1", "month1"]].round(1).to_string(index=False))
