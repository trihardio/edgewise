"""Step 6: the short menus side by side; the honest chain that also picks its books each January; random menus; volatility target; double costs."""
from mix import *
R, D = pd.read_parquet(H / "data/R.parquet"), pd.read_parquet(H / "data/D.parquet"); T = plan_table(R); R2 = load(2); C40 = dict(cr=.5, id=.4, us=.4)
CORE = ["flow2", "listing2", "leaders", "nrank", "state", "engineA", "cef"]; SIX = ["flow2", "vote", "nthree", "engineA", "filing", "twmain"]
def dead(menu, w, m, n): t = T.copy(); t.loc[n, "plan"] = 0.; return forward(D, t, w, m, N=8000)["yr"]
rows = []
for name, menu in dict(round19=CORE, six=SIX, six_lean=SIX + ["lean"], six_lean_team=SIX + ["lean", "teamexit"], six_listing=SIX + ["listing2"], six_shield=SIX + ["wshield"], six_noTaiwan=[x for x in SIX if x != "twmain"], six_kick=SIX + ["kick"], six_lean_carry=SIX + ["lean", "carry"]).items():
    x = chain(R, menu, C40, 2.); s = summ(x); w, m = alloc(R, 2027, menu, C40, 2.); f, h = forward(D, T, w, m, N=8000), forward(D, T, w, m, case="half", N=8000); big = (w * (T.plan[w.index] - CASH)).idxmax()
    rows.append(dict(name=name, money="/".join(f"{100*v:.0f}" for v in m), gross=round(notional(w, m), 1), yr=s["yr"], sr=s["sr"], dd=s["dd"], wm=s["wm"], exbest=s["exbest"], x2=summ(chain(R2, menu, C40, 2.))["yr"], years=s["years"], plan=f["yr"], lo=f["lo"], bad=f["dd_bad"], half=f["half"], halfwrong=h["yr"], best=big, bestdead=dead(menu, w, m, big)))
print(pd.DataFrame(rows).to_string(index=False))


from s7_pick import pick, pool
for k in (2, 3):
    for by in ("sharpe", "return"):
        M = {y: pick(R, y, k, pool, by) for y in range(2022, 2028)}; x = chain(R, M, C40, 2.); x1 = chain(R, M, C40, 1.); print(f"books picked each January, {k} a place, by {by}: crypto 2x", summ(x), "| 1x", {a: summ(x1)[a] for a in ("yr", "sr", "dd")}, "| 2x costs", summ(chain(R2, M, C40, 2.))["yr"]); print("   2022", M[2022], "2026", M[2026], "2027", M[2027])
        if k == 3 and by == "sharpe": x.rename("ret").rename_axis("date").to_csv(H / "returns_rolling_menu.csv", float_format="%.8f")
oldp = [n for n in pool if n in OLD]; M = {y: pick(R, y, 3, oldp) for y in range(2022, 2028)}; print("same, round 19 books only:", summ(chain(R, M, C40, 2.)))
rng = np.random.default_rng(1); g = []
for _ in range(200): menu = [b for p, k in (("cr", 1), ("id", 2), ("us", 3)) for b in rng.choice([n for n in pool if PL[n] == p], k, replace=False)]; s = summ(chain(R, menu, C40, 2.)); g.append((s["yr"], s["sr"], s["dd"]))
g = np.array(g); s = summ(chain(R, SIX, C40, 2.)); print("200 random menus of the same shape: median yr/sr/dd", np.median(g, 0).round(2), "| six beats", (100 * np.array([(g[:, 0] < s["yr"]).mean(), (g[:, 1] < s["sr"]).mean(), (g[:, 2] > s["dd"]).mean()])).round(), "% of them")
for vt in (None, 1.0, 1.25, 1.5): print("volatility target, up to", vt, "| six", {a: b for a, b in summ(chain(R, SIX, C40, 2., vt=vt)).items() if a != "years"}, "| 1x", {a: b for a, b in summ(chain(R, SIX, C40, 1., vt=vt)).items() if a in ("yr", "sr", "dd")})
