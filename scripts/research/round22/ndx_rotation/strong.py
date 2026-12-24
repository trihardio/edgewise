"""Everything about owning the strongest members: 14 ways to measure strength, 3 to 15 names, act every 5, 21 or 63 sessions, sell at once or late, two weightings, all members or the 40 largest. -> data/strong.npz (average of the start days, one row a version)"""
import sys, time
from sim import *
MOM = comp(["sr252", "rm126", "r126_21", "hi252"]); g = np.load(D / "feat2.npz"); rel = rk(g["rel252"].astype("f8")); q = lambda k: rk(k)
SC = {k: rk(k) for k in ("r252_21", "r126_21", "r126", "sr252", "rm252", "rm126", "hi252")} | {"rel252": rel, "mom": MOM, "mom+ear": rk(MOM) + .5 * rk("ear2"), "mom+margin": rk(MOM) + .5 * rk(comp(["f_qdom", "f_qdgm"])), "mom+cash": rk(MOM) + .5 * rk(comp(["f_cfoa", "f_fcfa"])), "mom+all": rk(MOM) + .33 * (rk("ear2") + rk(comp(["f_qdom", "f_qdgm"])) + rk(comp(["f_cfoa", "f_fcfa"]))), "mom+size": rk(MOM) + .5 * rk("lmc")}
crank = pd.DataFrame(np.where(M, CAP, np.nan)).rank(axis=1, ascending=False).values
if __name__ == "__main__":
    H = int(sys.argv[1]); out, nm, rows = [], [], []; t0 = time.time(); off = range(5) if H == 5 else range(0, 21, 4) if H == 21 else range(0, 63, 12)
    for sn, S0 in SC.items():
        for U in (40, 200):
            S = np.where(crank <= U, S0, np.nan)
            for N in (3, 5, 7, 10, 15):
                for kf in (1, 2, 3):
                    if N * kf > U: continue
                    for how in ("eq", "scap"):
                        r = run(S, N, H, keep=N * kf, how=how, offs=off, start=2011); s = stats(r, *span(2011, 2026)); a = stats(r, *span(2011, 2018)); b = stats(r, *span(2019, 2026)); nm.append(f"{sn}|{U}|{H}|{N}|{kf}|{how}"); out.append(r.mean(1).astype("f4")); rows.append((sn, U, H, N, kf, how, a["over"], b["over"], s["over"], s["alpha"], s["t"], s["sh"], s["cagr"], s["lo"], s["hi"], s["dd"], run.turn))
    o = pd.DataFrame(rows, columns="score U H N keep how over_a over_b over alpha t sh cagr lo hi dd turn".split()); o.to_csv(D / f"strong_{H}.csv", index=False); np.savez(D / f"strong_{H}.npz", X=np.array(out), nm=np.array(nm)); print(H, len(o), round(time.time() - t0), "s"); log(f"strong, every {H} sessions", len(o), "14 strength measures x 2 size floors x 5 name counts x 3 keep x 2 weightings", "see NOTES")
