"""Step 7: step by step from round 20's aggressive account at crypto 2x, and whether anything else still adds once the final six are in."""
from mix21 import *
R, R2, D = (pd.read_parquet(P / f"data/{k}.parquet") for k in ("R", "R2", "D")); T = plan(R); F6 = ["flowv", "leanv", "vote", "nthree", "engineA", "fasth"]; rows = []
def row(name, menu, ref=None, fc=2.):
    s = summ(chain(R, menu, C40, fc)); w, m = alloc(R, 2027, menu, C40, fc); f = pd.DataFrame([forward(D, T, w, m, seed=k) for k in (7, 8, 9)]).mean(); r = dict(name=name, yr=s["yr"], sr=s["sr"], dd=s["dd"], x2=summ(chain(R2, menu, C40, fc))["yr"], plan=round(f.yr, 1), bad=round(f.dd_bad, 1), wm_bad=round(f.wm_bad, 1), half=round(f.half, 1))
    if ref: r["added"] = round(((f.yr - 4) / f.dd_bad / ((ref["plan"] - 4) / ref["bad"]) - 1) * (ref["plan"] - 4), 1)
    rows.append(r); return r
a = row("round 20 aggressive", R20A); row("+ do-not-hold list on Flow Book and Lean", ["flowv", "leanv", *R20A[2:]], a); b = row("+ Filing Drift at the first auction, hedged = final six", F6, a)
for n in ("auction", "twpub", "farm", "grain", "crowd", "reopen", "calmbull", "leanokx", "pickerv", "shared", "myq", "carry3", "btc4", "calmnot"): row("final six + " + n, F6 + [n], b)
row("final six, Nine IDX for Vote", ["idx9" if n == "vote" else n for n in F6], b); row("final six, Vote Plus for Vote", ["voteplus" if n == "vote" else n for n in F6], b); row("final six, OKX Lean for Lean", ["leanokx" if n == "leanv" else n for n in F6], b); row("final six, Crowd Clock for Engine A", ["crowd" if n == "engineA" else n for n in F6], b); row("final six + listing2 (round 19)", F6 + ["listing2"], b)
q = pd.DataFrame(rows); q.to_csv(P / "steps.csv", index=False); print(q.astype({c: float for c in ("yr", "sr", "dd", "x2")}).to_string(index=False))
