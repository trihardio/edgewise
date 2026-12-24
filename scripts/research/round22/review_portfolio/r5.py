"""5. Round 21's six and this round's six on the same random paths, margin at the US broker with the dead companies in, IDX files against their reviewer, December 2026, smallest account."""
from own import *
R = panel(); P = pd.read_parquet(R22 / "portfolio/data/R.parquet"); O = ["flowc", "lean_old", "vote_old", "engineA", "fast_d"]
for c in ("lean_old", "vote_old", *[f"three_old{k}" for k in range(5)]): R[c] = P[c]; PLACE[c] = "cr" if c[0] == "l" else "id"; HIND[c] = .5
HIND["fast_d"] = .5; SAYS.update(lean_old=.21, vote_old=.222, **{f"three_old{k}": .278 for k in range(5)}); LOSS["lean_old"] = .273; STAND["lean_old"] = "lean_hist"
b = pd.read_parquet(R22 / "portfolio/data/pairs_idx.parquet"); s252 = lambda r: (round(100 * float((1 + r).prod() ** (252 / len(r)) - 1), 1), round(float(r.mean() / r.std() * 252 ** .5), 2), round(100 * float((1 - (1 + r).cumprod() / (1 + r).cumprod().cummax()).max()), 1)); print("IDX in rupiah: Vote Book 1% band", s252(b.vote_new1), "(its reviewer 34.7 / 2.31 / 16.9) | Neural Three", s252(b.three_new), "(42.6 / 1.58 / 32.6)")
f = csv(R22 / "review_idx_books_2/returns_repaired_neural_three_five_days.csv"); q = cal(b.index, b.three_new); print("three_new against the file", float((f - q).abs().max()))
W = (1 + R.loc["2022":END, SIX]).resample("W").prod() - 1; print("the two IDX books, weekly", round(float(W.vote_new1.corr(W.three_new)), 2), "| highest other pair", round(float(W.corr().where(lambda c: c < .999).drop(index="vote_new1", columns="three_new").max().max()), 2))
z = np.load(R22 / "review_us_dead/data/run_final.npz"); print("shares files", {k: z[k].shape for k in list(z)[:12]})
w6 = weights(R, 2026, SIX, *ACC["steady"])[0]; print("December 1-20, 2026 without Flow Book", {a: round(100 * float((weights(R, 2026, SIX, *v)[0].drop("flowc") * ((1 + R.loc["2026-12-01":"2026-12-20", SIX[1:]]).prod() - 1)).sum()), 1) for a, v in ACC.items()}, "| account where the Vote Book holds Rp 100m: $", {a: round(1e8 * float(fx().iloc[-1]) / float(weights(R, 2027, SIX, *v)[0]["vote_new1"])) for a, v in ACC.items()})
N = plan(R, SIX)
for a, (cap, fc, fu) in ACC.items():
    new, old = [], []; w, m = weights(R, 2027, SIX, cap, fc, fu)
    for s in range(1, 6):
        new.append([forward(R, w, m, N, fu, seed=s, N=6000)[k] for k in ("yr", "bad", "half")]); k = s - 1; M = [*O[:3], f"three_old{k}", *O[3:]]; T = plan(R, M); fo = 1.5 if a == "moonshot" else fu; v, mm = weights(R, 2027, M, cap, fc, fo); old.append([forward(R, v, mm, T, fo, seed=s, N=6000)[k] for k in ("yr", "bad", "half")])
    new, old = np.array(new), np.array(old); g = new - old; print(f"{a}: planned / bad fall / half, new {new.mean(0).round(2).tolist()} old {old.mean(0).round(2).tolist()} | difference {g.mean(0).round(2).tolist()}, from {g.min(0).round(1).tolist()} to {g.max(0).round(1).tolist()}", flush=True)
