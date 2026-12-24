"""Step 2: every new book added to, or swapped into, round 20's aggressive menu at crypto 1x. Then the same with books picked each January from earlier years only."""
from mix21 import *
R, R2 = (pd.read_parquet(P / f"data/{k}.parquet") for k in ("R", "R2")); T = plan(R); T.to_csv(P / "books.csv", float_format="%.4f"); Z = R[NAMES].copy(); Z.loc["2024-07-01":"2024-12-31", "leanokx"] = 0.; D = M.dense(Z); D.to_parquet(P / "data/D.parquet")
sw = lambda a, *b: [x for x in R20A if x not in a] + list(b); rows, base = [], None
def row(name, menu, cap=C40, fc=1.):
    global base
    c = chain(R, menu, cap, fc); s = summ(c); w, m = alloc(R, 2027, menu, cap, fc); f = pd.DataFrame([forward(D, T, w, m, seed=k, N=6000) for k in (7, 8)]).mean(); h = forward(D, T, w, m, case="half", N=6000)
    if base is None: base = (c, f)
    a, b = c, base[0]; d = np.log1p(a * b.std() / a.std()) - np.log1p(b); d5 = d.rolling(21).sum().iloc[20::21]; t = d5.mean() / d5.std() * len(d5) ** .5 if d5.std() > 0 else 0
    q, g = (f.yr - 4) / f.dd_bad, (base[1].yr - 4) / base[1].dd_bad
    rows.append(dict(name=name, yr=s["yr"], sr=s["sr"], dd=s["dd"], x2=summ(chain(R2, menu, cap, fc))["yr"], tested_gain=round(d.mean() * 36500, 1), t=round(t, 1), plan=round(f.yr, 1), bad=round(f.dd_bad, 1), plan_half=h["yr"], added=round((q / g - 1) * (base[1].yr - 4), 1)))
row("round 20 aggressive at 1x", R20A)
for n, m in [("Flow with list", sw(["flow2"], "flowv")), ("Lean with list", sw(["lean"], "leanv")), ("both with list", sw(["flow2", "lean"], "flowv", "leanv")), ("+Picker with list", sw([], "pickerv")), ("Shared for Flow and Lean", sw(["flow2", "lean"], "shared")), ("Shared for Lean", sw(["lean"], "shared")), ("+Shared", sw([], "shared")),
             ("Lean OKX for Lean", sw(["lean"], "leanokx")), ("+Lean OKX", sw([], "leanokx")), ("+Calm in Bulls", sw([], "calmbull")), ("+Carry capped", sw([], "carry3")), ("+Reopen Fade", sw([], "reopen")), ("+BTC cycle", sw([], "btc4")),
             ("Vote Plus for Vote", sw(["vote"], "voteplus")), ("Nine IDX for Vote,Three", sw(["vote", "nthree"], "idx9")), ("Nine IDX for Vote", sw(["vote"], "idx9")), ("+Report Vote", sw([], "reportv")), ("+Slow Rupiah", sw([], "slowidr")),
             ("Slow Dollar for Engine A", sw(["engineA"], "slowusd")), ("+Crowd Clock", sw([], "crowd")), ("Crowd for Engine A", sw(["engineA"], "crowd")), ("+Taiwan publication", sw([], "twpub")), ("+Auction Clock", sw([], "auction")), ("+Calm not asleep", sw([], "calmnot")), ("+Grain Flow", sw([], "grain")), ("+Farm Suppliers", sw([], "farm")),
             ("Filing fast for Filing", sw(["filing"], "fast")), ("Filing fast+hedge for Filing", sw(["filing"], "fasth")), ("pending: +hourly six", sw([], "six")), ("+Malaysia", sw([], "myq")), ("+Hong Kong", sw([], "hkq")), ("+Singapore", sw([], "sgq"))]: row(n, m)
t = pd.DataFrame(rows); t.to_csv(P / "add_one.csv", index=False); print(t.to_string(index=False))
from s7_pick import pick, pool
old = pool; new = old + [n for n in NEW21 if n not in ("grain", "farm")]; out = []
for k in (2, 3):
    for by in ("sharpe", "ret"):
        for nm, q in (("old", old), ("old+new", new), ("old+new, no Taiwan either way", [n for n in new if not n.startswith("tw")]), ("old, no Taiwan", [n for n in old if not n.startswith("tw")])):
            menu = {y: pick(R, y, k, q, by) for y in range(2022, 2028)}; c = chain(R, menu, C40, 2.); s = summ(c); out.append(dict(k=k, by=by, pool=nm, yr=s["yr"], sr=s["sr"], dd=s["dd"], exbest=s["exbest"], x2=summ(chain(R2, menu, C40, 2.))["yr"], years=s["years"])); print(out[-1], "2027:", menu[2027], flush=True)
pd.DataFrame(out).to_csv(P / "rolling_menus.csv", index=False)
