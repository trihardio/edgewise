"""Is January special? The averaged hedged account and the averaged all + hedged account with the yearly renewal in each of the twelve months. 2x costs."""
from lib import *
import lib
ALLH, T = ("erc", "minvar", "half", "money"), (12, 24, 45); HP = [n for n in REAL if n in HEDGED]; out = []
for k in range(12):
    s = pd.Timedelta(days=30 * k); Z = R2.copy(); Z.index = Z.index - s; Z = Z[Z.index.normalize() == Z.index]; res = {}
    lib.R1 = lib.R2 = Z
    for nm, pools in (("hedged", (HP,)), ("all+hedged", (HP, REAL))):
        W = {}
        for y in range(2022, 2027):
            q = []
            for p in pools:
                for t in T:
                    ns, ex, _ = menu(Z, y, p, t)
                    for h in ALLH: q.append(weights(Z, y, ns, ex, h).to_dict())
            W[y] = pd.DataFrame(q).fillna(0).mean()
        x = chain(Z, W, t1=pd.Timestamp("2026-11-30") - s); x.index = x.index + s; res[nm] = x; g = green(x); out.append(dict(pool=nm, month=k + 1, start=str(x.index[0])[:10]) | {c: g[c] for c in ("yr", "sr", "dd", "day", "week", "month", "wd", "rm")})
t = pd.DataFrame(out); t.to_csv(H / "data/e8.csv", index=False, float_format="%.3f"); print(t.round(1).to_string(index=False)); print(t.groupby("pool")[["yr", "sr", "dd", "day", "week", "month"]].agg(["mean", "min", "max"]).round(1).T.to_string())
