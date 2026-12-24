"""The book grid: score x how many of the largest members may be chosen x names x how long a name is kept x weighting. Five start days (every fourth session). -> data/grid.npz: X (versions, days) average of the start days, S (versions, start days) not kept"""
import time
from sim import *
w = np.load(D / "wide2.npz"); W = np.nanmean([rk(w[k].astype("f8")) for k in ("f2_h3_all_3000", "f2_h6_all_3000", "f2_h12_all_3000")], 0)
MOM = comp(["sr252", "rm126", "r126_21", "hi252"]); TEXT = comp(["r252_21", "hi252", "f_sue", "ear", "f_gpa", "f_qsg", "-iss12", "-f_acc", "i_net"]); PEAD = comp(["ear2", "f_qdom", "f_qdgm", "f_qdni"]); QUAL = comp(["f_cfoa", "f_fcfa", "f_cbop"])
SC = dict(wide=W, mom=MOM, text=TEXT, wide_mom=rk(W) + rk(MOM), wide_mom_pead=rk(W) + rk(MOM) + rk(PEAD), qual_mom_pead=rk(QUAL) + rk(MOM) + rk(PEAD), random=np.random.default_rng(1).random((T, K)))
crank = pd.DataFrame(np.where(M, CAP, np.nan)).rank(axis=1, ascending=False).values; out, nm = [], []; t0 = time.time(); rows = []
if __name__ == "__main__":
    for sn, S0 in SC.items():
        for U in (25, 50, 200):
            S = np.where(crank <= U, S0, np.nan)
            for N in (5, 10, 15):
                for kf in (1, 2):
                    if N * kf > U: continue
                    for how in ("eq", "scap"):
                        r = run(S, N, 21, keep=N * kf, how=how, offs=range(0, 21, 4), start=2013); a = stats(r, *span(2013, 2019)); b = stats(r, *span(2020, 2026)); s = stats(r, *span(2013, 2026)); nm.append(f"{sn}|{U}|{N}|{kf}|{how}"); out.append(r.mean(1).astype("f4")); rows.append((sn, U, N, kf, how, a["over"], b["over"], a["alpha"], b["alpha"], s["alpha"], s["t"], s["sh"], s["cagr"], s["dd"], run.turn))
    o = pd.DataFrame(rows, columns="score U N keep how over_a over_b al_a al_b alpha t sh cagr dd turn".split()); o.to_csv(D / "grid.csv", index=False); np.savez(D / "grid.npz", X=np.array(out), nm=np.array(nm)); print(len(o), "versions", round(time.time() - t0), "s")
    for c in ("score", "U", "N", "keep", "how"): print(o[o.score != "random"].groupby(c)[["over_a", "over_b", "al_a", "al_b", "alpha", "t", "sh"]].mean().round(2).to_string())
    print(o[o.score == "random"].groupby("U")[["over_a", "over_b", "al_a", "al_b", "alpha", "t", "sh"]].mean().round(2).to_string()); print(o.sort_values("t").tail(8).round(2).to_string()); log("grid 1", len(o), "7 scores x 3 size floors x 3 name counts x 2 keep x 2 weightings", "see NOTES")
