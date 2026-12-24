"""Crowd Fade with the lab's ten sets and its way of taking the price move out (read from c4_crowd.py), in my engine; then the attacks."""
from lib import *
import warnings; warnings.filterwarnings("ignore")
part = sys.argv[1]; s0 = days.get_loc(pd.Timestamp("2022-01-01")); q0 = days.get_loc(pd.Timestamp("2023-01-01")); m = M & CAN
V = {q: val(q) for q in ("B_ls", "Y_ls", "B_tta", "G_ls", "O_ls", "G_tta", "O_tta")}
SETS = {"B": ["B_ls"], "Y": ["Y_ls"], "T": ["B_tta"], "BY": ["B_ls", "Y_ls"], "BT": ["B_ls", "B_tta"], "BYT": ["B_ls", "Y_ls", "B_tta"], "G": ["G_ls"], "ls4": ["B_ls", "Y_ls", "G_ls", "O_ls"], "ls4tta3": list(V), "BYG": ["B_ls", "Y_ls", "G_ls"]}
o = pd.DataFrame(Z["O"].astype(float), grid, C); o0 = o[o.index.hour == 0].reindex(days).ffill(); r1, r7 = (np.nan_to_num(rk(np.where(m, (o0 / o0.shift(j) - 1).to_numpy(), np.nan)) - .5) for j in (1, 7))
def signal(keys, w, take):
    z = np.stack([rk(np.where(m, -V[q].rolling(w, min_periods=1).mean(), np.nan)) for q in keys]); s = np.nanmean(z, 0)
    if not take: return s
    ok = np.isfinite(s); y = np.nan_to_num(rk(s) - .5); b1, b7 = (((y * x * ok).sum(1) / np.maximum((x * x * ok).sum(1), 1e-9))[:, None] for x in (r1, r7)); return np.where(ok, y - .5 * (b1 * r1 + b7 * r7), np.nan)
sm = lambda W, h: pd.DataFrame(W).rolling(h, min_periods=1).mean().to_numpy()
def simple(W): d = np.abs(np.diff(W, axis=0, prepend=np.zeros((1, k)))); return ((W * (R1 - F)).sum(1) - (d * COST).sum(1)).astype("float32")
def blend(top): return sum(sm(book(signal(SETS[s], w, tk), c, .1, 1, s0), h) for s, w, c, h, tk in top) / len(top)
s_ = lambda d: f"{d['cagr']}/{d['sharpe']}/{d['dd']} {d['yr']} nobest {d['nobest']}"
if part == "build":
    R = {}
    for s, keys in SETS.items():
        for w in (1, 3, 7, 14):
            for tk in (0, 1):
                sig = signal(keys, w, tk)
                for c in (.1, .2, .3):
                    b = book(sig, c, .1, 1, s0)
                    for h in (3, 7, 14): R[(s, w, c, h, tk)] = simple(sm(b, h))
        print(s, stat(pd.DataFrame({q: v for q, v in R.items() if q[0] == s}, days).iloc[s0:n - 1].mean(axis=1)), flush=True)
    R = pd.DataFrame(R, days).iloc[s0:n - 1]; R.to_pickle(H / "data/crowd_versions_labsets.pkl"); print("all 720", stat(R.mean(axis=1)))
    W, W2, pk = np.zeros((n, k)), np.zeros((n, k)), {}
    for y in (2023, 2024, 2025, 2026):
        p = R[R.index < f"{y - 1}-12-31"]; sh = p.mean() / p.std(); g = [c for c in R if c[0] != "G" or y >= 2025]; pk[y] = list(sh[g].nlargest(20).index); W[days.year == y] = blend(pk[y])[days.year == y]; print(y, pd.Series([v[0] for v in pk[y]]).value_counts().to_dict(), flush=True)
    np.save(H / "data/w_crowd_labsets.npy", W.astype("float32")); bad = np.load(H / "data/w.npz")["bad"]; x = account(ban(W, bad), .001, s0=q0); x.rename("ret").rename_axis("date").to_csv(H / "data/mine_Crowd_Fade_labsets.csv")
    L = pd.read_csv(H.parent / "coin_books_2/returns_crowd_fade.csv", index_col=0, parse_dates=True).ret; print("rolling, one account", s_(stat(x)), "| lab", s_(stat(L)), "| corr", round(x.corr(L), 3), {y: round(float(g.corr(L)), 3) for y, g in x.groupby(x.index.year)})
if part == "attack":
    bad = np.load(H / "data/w.npz")["bad"]; W = np.load(H / "data/w_crowd_labsets.npy").astype(float); X = ban(W, bad); x, tu, gr, p = account(X, .001, s0=q0, detail=True); print("base", s_(stat(x)), "gross", round(float(gr.mean()), 2), "turnover", round(float(tu.mean()), 3))
    print("green days/weeks/months", [round(100 * float((q > 0).mean())) for q in (x, x.resample("W").sum(), x.resample("ME").sum())], "worst day", round(100 * x.min(), 1), "Q4 2026", round(100 * float((1 + x["2026-10":]).prod() - 1), 1))
    print("no list", s_(stat(account(W, .001, s0=q0)))); print("no band", s_(stat(account(X, 0, s0=q0)))); print("2x costs", s_(stat(account(X, .001, cost=2., s0=q0)))); print("a day late", s_(stat(account(np.vstack([X[:1] * 0, X[:-1]]), .001, s0=q0))))
    for hh in (8, 12): r, can = prices(hour=hh); print(f"traded at {hh}:00", s_(stat(account(X, .001, s0=q0, r=r, can=can))))
    c = p[q0:n - 1].sum(0); o_ = np.argsort(-c); print("best coins", [(C[j], round(100 * c[j], 1)) for j in o_[:10]], "total", round(100 * c.sum(), 1))
    for mm in (3, 10): Y = W.copy(); Y[:, o_[:mm]] = 0; print(f"without its {mm} best", s_(stat(account(ban(Y, bad), .001, s0=q0))))
    b = pd.Series(R1[:, C.index("BTCUSDT")] - F[:, C.index("BTCUSDT")], days)[x.index]; al = pd.Series([R1[t][m[t]].mean() for t in range(n)], days)[x.index]
    # is it only momentum? the same book on 1, 3, 7, 14 and 30-day price ranks
    mom = {j: sum(sm(book(np.where(m, (o0 / o0.shift(j) - 1).to_numpy(), np.nan), c, .1, 1, s0), h) for c in (.1, .2, .3) for h in (3, 7, 14)) / 9 for j in (1, 7, 14, 30)}; MM = pd.DataFrame({j: account(v, .001, s0=q0) for j, v in mom.items()}); print("plain momentum books", {j: s_(stat(MM[j])) for j in MM})
    A = np.column_stack([np.ones(len(x)), b, al, MM.to_numpy()]); q = np.linalg.lstsq(A, x, rcond=None)[0]; res = x - A @ q; se = res.std() * np.sqrt(np.linalg.inv(A.T @ A)[0, 0]); print("betas bitcoin, average coin, momentum 1/7/14/30:", q[1:].round(2), f"left over {36500 * q[0]:.1f} points a year, t {q[0] / se:.1f}")
    lean = pd.read_csv(H / "data/mine_Lean_All_Exchanges.csv", index_col=0, parse_dates=True).ret; print("corr with my Lean All Exchanges", round(x.corr(lean), 2), "weekly", round(x.resample("W").sum().corr(lean.resample("W").sum()), 2))
    hY = np.isfinite(V["Y_ls"].to_numpy()); e = np.array([R1[t][m[t] & hY[t]].mean() - R1[t][m[t] & ~hY[t]].mean() if (m[t] & ~hY[t]).any() else np.nan for t in range(s0, days.get_loc(pd.Timestamp("2026-10-31")))]); e = e[np.isfinite(e)]; print(f"having a Bybit value: with minus without {1e4 * e.mean():+.1f} bp a day, t {e.mean() / e.std() * len(e) ** .5:.1f}, days {len(e)}")
    R = pd.read_pickle(H / "data/crowd_versions_labsets.pkl"); print("all 720 averaged, since 2023", s_(stat(R["2023":].mean(axis=1)))); f = R[[c for c in R if c[0] == "BY"]].mean(axis=1); print("Binance + Bybit averaged, since 2022", s_(stat(f)))
    rng = np.random.default_rng(5); z = []
    for _ in range(60):
        Y = np.zeros_like(X)
        for t in range(q0, n - 1):
            if (t - q0) % 5 == 0: pm = rng.permutation(k)
            j = np.flatnonzero(m[t]); Y[t, j[np.argsort(pm[j])]] = X[t, j]
        z.append(stat(account(Y, 0., cost=0., s0=q0))["sharpe"])
    print("shuffled coins, no costs: mean", round(np.mean(z), 2), "95%", round(np.quantile(z, .95), 2), "max", max(z), "| the book, no costs", stat(account(X, .001, cost=0., s0=q0))["sharpe"])
