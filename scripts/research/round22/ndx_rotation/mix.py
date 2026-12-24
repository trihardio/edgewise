"""The lead made calmer. Votes: several measures of strength each name their three strongest, five start days run side by side; so the account holds 5 to 15 names, most in the ones that every measure agrees on. Then size by its own swings, the index gate, and mixes with the filings model and QQQ."""
from sim import *
from gate import gate, voltgt, mq
w2 = np.load(D / "wide2.npz"); W = np.nanmean([rk(w2[k].astype("f8")) for k in ("f2_h3_all_3000", "f2_h6_all_3000", "f2_h12_all_3000")], 0)
SETS = {"6m": ["r126", "r126_21"], "6m+res": ["r126", "r126_21", "rm126", "sr126"], "6-12m": ["r126", "r126_21", "rm126", "sr126", "r189_21", "r252_21", "rm252", "sr252"]}
def book(names, N=3, H=21, kf=2, off=None, start=2011): return np.stack([run(rk(k), N, H, keep=kf * N, offs=off or range(0, H, max(1, H // 5)), start=start) for k in names]).mean(0)
def daily(r): return r.mean(1)          # every start day side by side
if __name__ == "__main__":
    B = {}
    for s, ks in SETS.items():
        for N in (2, 3, 5): B[f"{s} N{N}"] = book(ks, N)
    q = lambda r: " ".join(f"{a} {x['cagr']:5.1f}% sh {x['sh']:.2f} dd {x['dd']:.0f} al {x['alpha']:.1f} t {x['t']:.1f} over {x['over']:.1f} |" for a, x in (("13-26", stats(r, *span(2013, 2026))), ("13-19", stats(r, *span(2013, 2019))), ("20-26", stats(r, *span(2020, 2026)))))
    print("QQQ".ljust(22), q(qqq))
    for k, r in B.items(): print(f"{k:22s}", q(daily(r)), flush=True)
    c = daily(B["6m+res N3"]); wd = daily(run(W, 10, 21, keep=20, offs=range(0, 21, 4), start=2013)); QG = mq(200).astype(float)
    V = {"core": c, "core vol25%": gate(c, voltgt(c, .25, 21))[:, 0], "core vol20%": gate(c, voltgt(c, .20, 21))[:, 0], "core vol30%": gate(c, voltgt(c, .30, 21))[:, 0], "core QQQ>200d": gate(c, QG)[:, 0], "core vol25 QQQ>200d": gate(c, voltgt(c, .25, 21) * QG[:, None])[:, 0], "wide 10": wd, "1/2 core 1/2 wide": (c + wd) / 2, "1/3 core wide QQQ": (c + wd + qqq) / 3, "1/2 core 1/2 QQQ": (c + qqq) / 2}
    V["mix vol20%"] = gate(V["1/2 core 1/2 wide"], voltgt(V["1/2 core 1/2 wide"], .2, 21))[:, 0]; V["mix vol25%"] = gate(V["1/2 core 1/2 wide"], voltgt(V["1/2 core 1/2 wide"], .25, 21))[:, 0]
    for k, r in V.items(): print(f"{k:22s}", q(r), flush=True)
    for k in ("core", "core vol25%", "wide 10", "1/2 core 1/2 wide", "mix vol25%"): print(k, years(V[k], 2013))
    print("QQQ", years(qqq, 2013)); log("mixes", 9 + 11, "3 vote sets x 3 counts; size, gate and mixes", "see NOTES")
