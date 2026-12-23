"""Step 3: my simulator against round 19's numbers, then every new book added to (or swapped into) the round 19 mix, same rule and money caps."""
from mix import *
import json
R = load(); R.to_parquet(H / "data/R.parquet"); T = plan_table(R); T.to_csv(H / "books.csv", float_format="%.4f"); D = dense(R); D.to_parquet(H / "data/D.parquet")
CORE = ["flow2", "listing2", "leaders", "nrank", "state", "engineA", "cef"]; HOT = ["flow2", "listing2", "leaders", "nthree", "pyramid", "engineA"]
C35, C40 = dict(cr=.35, id=.35, us=.35), dict(cr=.5, id=.4, us=.4)
z = R.copy(); z["cef"] -= .03 / 365
print("reproduce round 19 (29.8/10.7, 48.9/13.2, 76.8/15.2):", *[(v := summ(chain(z, m, c, f)))["yr"] and (v["yr"], v["dd"]) for m, c, f in ((CORE, C35, 1), (CORE, C40, 2), (HOT, C40, 2.5))])
rows = []
def row(name, menu, cap=C40, fc=1., fu=1., keep=True):
    c = chain(R, menu, cap, fc, fu); s = summ(c); w, m = alloc(R, 2027, menu, cap, fc, fu); f = forward(D, T, w, m, fu, N=8000); h = forward(D, T, w, m, fu, "half", N=8000); vol = c.std() * 365 ** .5 * 100
    r = dict(name=name, money="/".join(f"{100*v:.0f}" for v in m), gross=round(notional(w, m), 1), **{k: s[k] for k in ("yr", "sr", "dd", "wm", "exbest")}, vol=round(vol, 1), plan=f["yr"], p_bad=f["dd_bad"], half=f["half"], plan_half=h["yr"], psr=round((f["yr"] - 4) / f["dd_bad"], 2)); rows.append(r); return r
row("base", CORE)
for n in ["lean", "kick", "teamexit", "crashnet", "carry", "miner", "upgrade", "prize", "asone", "drain", "etf", "wcoin", "qopen", "widx", "filing", "twmain", "twtpex", "wus", "phys", "paper", "picker"]: row("+" + n, CORE + [n])
sw = lambda a, *b: [x for x in CORE if x not in a] + list(b)
row("leaders>vote", sw(["leaders"], "vote")); row("IDX>vote", sw(["leaders", "nrank", "state"], "vote")); row("IDX>vote,nthree", sw(["leaders", "nrank", "state"], "vote", "nthree")); row("IDX>vote,nrank", sw(["leaders", "nrank", "state"], "vote", "nrank"))
row("cef>sshield", sw(["cef"], "sshield")); row("cef>wshield", sw(["cef"], "wshield"))
row("IDX>vote,nthree +filing", sw(["leaders", "nrank", "state"], "vote", "nthree", "filing"))
t = pd.DataFrame(rows); b = t.iloc[0]; t["same_risk"] = (((t.plan - 4) / t.p_bad / ((b.plan - 4) / b.p_bad) - 1) * (b.plan - 4)).round(1); rows = []; steps = [("round 19 aggressive", CORE), ("IDX: Vote Book and Neural Three for the three", sw(["leaders", "nrank", "state"], "vote", "nthree"))]
steps += [("+ Filing Drift", steps[-1][1] + ["filing"])]; steps += [("+ Big Money Lean", steps[-1][1] + ["lean"])]; steps += [("- Listing Short 2", [x for x in steps[-1][1] if x != "listing2"])]; steps += [("- Discount Snapback", [x for x in steps[-1][1] if x != "cef"])]
for a, b in steps: row(a, b, fc=2.)
print("step by step at crypto 2x"); print(pd.DataFrame(rows).drop(columns=["vol", "psr"]).to_string(index=False)); pd.DataFrame(rows).to_csv(H / "steps.csv", index=False)
t.to_csv(H / "add_one.csv", index=False); print(t[["name", "yr", "sr", "dd", "plan", "p_bad", "plan_half", "same_risk"]].to_string(index=False))
