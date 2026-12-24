"""The lab's 118 fact-directions written again on my panel, then the January choice; compared day by day with the lab's csv. Saves weights."""
from eng import *
def mp_roll(x, n, f, mp): return getattr(pd.DataFrame(x).rolling(n, min_periods=mp), f)().values
def pool118():
    F = {}; O_ = OI; Q = np.where(alive, q, np.nan)
    has = np.isfinite(L) & np.isfinite(S)
    for n in (3, 7, 14, 21, 30, 45, 60):
        k = max(1, n // 2); l, s = mp_roll(L, n, "sum", k), mp_roll(S, n, "sum", k); oo = mp_roll(O_, n, "mean", 1); oo = np.where(oo > 1e4, oo, np.nan)
        F[f"oi{n}"] = -(l - s) / oo; F[f"share{n}"] = -(l - s) / (l + s + 1000); F[f"daysgn{n}"] = -mp_roll(np.where(has, np.sign(L - S), np.nan), n, "mean", k)
        v = mp_roll(Q, n, "mean", 1); F[f"vol{n}"] = -(l - s) / np.where(v > 1e5, v, np.nan)
        d = np.maximum(lag(mp_roll(L + S, 60, "mean", 20)), 500); F[f"zsum{n}"] = -mp_roll(np.clip((L - S) / np.where(np.isfinite(d), d, np.nan), -10, 10), n, "mean", k)
    tu = LU + SU; tu = np.where(tu > 20, tu, np.nan); oi = np.where(OI > 1e4, OI, np.nan); m1 = np.where(med > 0, med, np.nan); out = {k: lag(v) for k, v in F.items()}
    out["users_per_vol"] = lag(np.log(tu)) - np.log(m1); out["oi_per_user"] = lag(np.log(oi / tu)); out["oi_per_vol"] = lag(np.log(oi)) - np.log(m1)
    r = np.where((LU > 10) & (SU > 10), LU / np.where(SU > 0, SU, np.nan), np.nan)
    for n in (3, 7, 14, 30):
        for nm, x in (("users", np.log(tu)), ("longusers", np.log(np.where(LU > 10, LU, np.nan))), ("shortusers", np.log(np.where(SU > 10, SU, np.nan))), ("oiuser", np.log(oi / tu)), ("lsr", np.log(r))): out[f"{nm}_chg{n}"] = lag(x - lag(x, n))
    out["lsr"] = lag(np.log(r)); return out
def daily(x, U):                                                          # one day's book, gross 1
    return book(x, U, .2, 1)
def smooth(w, n=14): return pd.DataFrame(w).rolling(n, min_periods=1).sum().values / n
def choose(R, k=10, years=(2024, 2025, 2026), by=None):
    p = {}
    for y in years: a = R[:f"{y - 1}-12-31"]; p[y] = list((a.mean() / a.std()).sort_values(ascending=False).index[:k])
    return p
def weights(Fz, U, pick, n=14):
    W = np.zeros((T, N)); need = {b for p in pick.values() for b in p}; B = {b: (1 if b[0] == "+" else -1) * smooth(daily(Fz[b[1:]], U), n) for b in need}
    for y, p in pick.items():
        for b in p: W[idx.year == y] += B[b][idx.year == y] / len(p)
    return W
if __name__ == "__main__":
    U = uni(); Fz = pool118(); print("facts", len(Fz)); R = {}
    for k, x in Fz.items(): w = smooth(daily(x, U)); R["+" + k] = sim(w, drift=True, a="2023-11-01"); R["-" + k] = sim(-w, drift=True, a="2023-11-01")
    R = pd.DataFrame(R); R.to_parquet(D / "R118.parquet"); pick = choose(R)
    for y, p in pick.items(): print(y, p)
    W = weights(Fz, U, pick); np.save(D / "W_strict.npy", W.astype("float32")); r = sim(W, drift=True); r.rename("ret").rename_axis("date").to_csv(D / "strict_mine.csv")
    lab = pd.read_csv(ROOT / "scripts/research/round22/crypto_new/returns_gate_crowd_strict.csv", index_col=0, parse_dates=True).ret
    print("mine", st(r)); print("lab ", st(lab)); j = pd.concat([r, lab], axis=1).dropna(); print("corr", j.corr().iloc[0, 1].round(4), "sum by year diff", ((j.iloc[:, 0] - j.iloc[:, 1]).groupby(j.index.year).sum() * 100).round(1).to_dict())
    print("2x", st(sim(W, 2, drift=True))); print("no funding, no cost", st(sim(W, 0, fund=False))); print("no funding", st(sim(W, fund=False, drift=True)))
    U2 = uni(101, 200); W2 = weights(Fz, U2, pick); print("fresh", st(sim(W2, drift=True)))
    labz = np.load(ROOT / "scripts/research/round22/crypto_new/data/panel.npz"); li = pd.DatetimeIndex(labz["idx"]); lc = list(labz["cols"]); com = [s for s in cols if s in lc]; print("lab coins", len(lc), "not in mine", [s for s in lc if s not in set(cols)][:20], "mine not lab", [s for s in cols if s not in set(lc)][:30])
    A = pd.DataFrame(labz["ret"], li, lc).reindex(idx)[com].values; B = pd.DataFrame(np.where(np.isfinite(o), ret, np.nan), idx, cols)[com].values; ok = np.isfinite(A) & np.isfinite(B); print("ret equal within 1e-4", (np.abs(A - B)[ok] < 1e-4).mean(), "n", ok.sum(), "only lab", (np.isfinite(A) & ~np.isfinite(B)).sum(), "only mine", (~np.isfinite(A) & np.isfinite(B)).sum())
    A = pd.DataFrame(labz["fp"], li, lc).reindex(idx)[com].values; B = pd.DataFrame(f, idx, cols)[com].values; mm = ok & (np.abs(A) + np.abs(B) > 0); print("fp corr", np.corrcoef(A[mm], B[mm])[0, 1], "mean lab/mine", A[mm].mean(), B[mm].mean())
    for a, b in (("2024", "2024"), ("2025", "2025"), ("2026-01", "2026-10"), ("2026-11", "2026-11"), ("2026-12", "2026-12")): s = (idx >= pd.Timestamp(a)) & (idx <= pd.Timestamp(b) + pd.offsets.MonthEnd(1 if "-" in b else 12)); q_ = mm & s[:, None]; print(" fp", a, np.corrcoef(A[q_], B[q_])[0, 1].round(3), A[q_].mean(), B[q_].mean())
