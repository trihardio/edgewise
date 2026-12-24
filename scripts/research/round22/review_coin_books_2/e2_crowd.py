"""Claim 3 rebuilt. The claim does not name the five mixes nor how the price rank is taken out; my guesses are marked."""
from lib import *
s0 = days.get_loc(pd.Timestamp("2022-01-01")); ex = dict(B=val("B_ls"), Y=val("Y_ls"), T=val("B_tta"), G=val("G_ls"), O=val("O_ls")); m = M & CAN
SETS = ["B", "Y", "T", "G", "O", "BY", "BG", "BYG", "BYGO", "BYTGO"]                                       # guess: the mixes
o = pd.DataFrame(Z["O"].astype(float), grid, C); o0 = o[o.index.hour == 0].reindex(days).ffill()             # price at t 00:00, known at the signal
p1, p7 = (rk(np.where(m, (o0 / o0.shift(j) - 1).to_numpy(), np.nan)) for j in (1, 7)); mom = (p1 + p7) / 2  # guess: half of the mean of the two ranks
def signal(st, w, take): 
    a = [rk(np.where(m, -ex[e].rolling(w, min_periods=1).mean(), np.nan)) for e in st]; x = np.nanmean(np.stack(a), 0) if len(a) > 1 else a[0]
    return x - .5 * mom if take else x
import warnings; warnings.filterwarnings("ignore")
VERS = [(s, w, c, h, tk) for s in SETS for w in (1, 3, 7, 14) for tk in (0, 1) for c in (.1, .2, .3) for h in (3, 7, 14)]
def weights(v): s, w, c, h, tk = v; return book(signal(s, w, tk), c, .1, h, s0)
def simple(W, cost=1.): d = np.abs(np.diff(W, axis=0, prepend=np.zeros((1, k)))); return (W * R1).sum(1) - (W * F).sum(1) - (d * COST * cost).sum(1)
if __name__ == "__main__":
    R = {}
    for s in SETS:
        for w in (1, 3, 7, 14):
            for tk in (0, 1):
                sig = signal(s, w, tk)
                for c in (.1, .2, .3):
                    b = book(sig, c, .1, 1, s0)
                    for h in (3, 7, 14): R[(s, w, c, h, tk)] = simple(pd.DataFrame(b).rolling(h, min_periods=1).mean().to_numpy())
        print(s, flush=True)
    R = pd.DataFrame(R, days).iloc[s0:n - 1]; R.to_pickle(H / "data/crowd_versions.pkl"); a = R.mean(axis=1); print("all 720 averaged, separate accounts", stat(a))
    print("by set", {s: stat(R[s].mean(axis=1))["yr"] for s in SETS})
    bad = np.load(H / "data/w.npz")["bad"]; W = np.zeros((n, k)); picks = {}
    for y in (2023, 2024, 2025, 2026):
        p = R[R.index < f"{y - 1}-12-31"]; days_in = (p != 0).sum(); sh = (p.mean() / p.std()).where(days_in > 250); sh = sh[[c for c in sh.index if not (set(c[0]) <= {"G"} and y < 2025)]]
        top = list(sh.nlargest(20).index); picks[y] = top; w = sum(weights(v) for v in top) / 20; W[days.year == y] = w[days.year == y]; print(y, "best 20 since 2022:", pd.Series([v[0] for v in top]).value_counts().to_dict(), "take out", sum(v[4] for v in top), flush=True)
    np.save(H / "data/w_crowd.npy", W.astype("float32")); q = days.get_loc(pd.Timestamp("2023-01-01")); w = ban(W, bad); x = account(w, .001, s0=q)
    print("rolling, one account", stat(x)); print("  band 0", stat(account(w, 0, s0=q))); print("  2x costs", stat(account(w, .001, cost=2., s0=q))); print("  no list", stat(account(W, .001, s0=q)))
    x.rename("ret").rename_axis("date").to_csv(H / "data/mine_Crowd_Fade.csv")
