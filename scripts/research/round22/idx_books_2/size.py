"""New data inside the books: company size and turnover from KSEI share counts (2010 on), liquidity waking up, age. Which third of the names that the Vote Book wants does better? Then the same split in the whole tradable list."""
from eng import *
import warnings; warnings.filterwarnings("ignore")
s = D("mix"); T, N = s.T, s.N; W = np.load(s.path / (sys.argv[1] if len(sys.argv) > 1 else "W5.npy")).astype("float64"); held = W > 0; pool = np.array(s.g("pool")); v20 = np.asarray(s.a["v20"], "float64"); F = np.asarray(s.a["F"], "float64"); Rq = pd.DataFrame(np.asarray(s.g("R"))).ffill().to_numpy(); pos = {n: j for j, n in enumerate(s.names)}
O = np.asarray(s.a["O"], "float64"); O = pd.DataFrame(np.where(s.a["tr"] & (O > 0), O, np.nan)).ffill().to_numpy(); r = np.zeros_like(O); r[:-2] = np.clip(O[2:] / O[1:-1] - 1, -.5, .6); r = np.nan_to_num(r)
sh_ = pd.read_parquet(ME / "data/ksei_sh.parquet"); sh_ = sh_[sh_.Code.isin(pos) & (sh_.num > 0)]; S = np.full((T, N), np.nan)
for d_, q in sh_.groupby("asof"):
    k = int(s.days.searchsorted(pd.Timestamp(d_), side="right")) + 4                       # known 5 sessions after the month end
    if k < T: S[k:k + 130, q.Code.map(pos).to_numpy(int)] = q.num.to_numpy()
cap = S * Rq; lag = lambda x, n: np.vstack([np.full((n, N), np.nan), x[:-n]]); seen = np.asarray(s.a["tr"]).cumsum(0); ent = np.zeros((T, N)); 
for t in range(1, T): ent[t] = np.where(held[t], ent[t - 1] + 1, 0)
ret = lambda n: F / lag(F, n) - 1; vol = pd.DataFrame(np.vstack([np.zeros((1, N)), F[1:] / F[:-1] - 1])).rolling(60, min_periods=40).std().to_numpy()
X = {"company value": cap, "turnover (value traded / company value)": v20 / cap, "liquidity against 60 sessions ago": v20 / lag(v20, 60), "liquidity against 250 sessions ago": v20 / lag(v20, 250), "value traded": v20, "sessions since listing": seen.astype(float), "sessions wanted": ent, "60-day swings": vol, "5-day return": ret(5), "20-day return": ret(20), "250-day return": ret(250), "price": Rq, "target size": W}
def thirds(x, U, lo="2011-01-01", hi="2026-12-14"):
    k = pd.DataFrame(np.where(U & np.isfinite(x), x, np.nan)).rank(axis=1, pct=True).to_numpy(); m = [np.where((k > a) & (k <= b), r, np.nan) for a, b in ((0, 1 / 3), (2 / 3, 1.01))]; g = pd.Series(np.nanmean(m[1], 1) - np.nanmean(m[0], 1), s.days)[lo:hi].where(pd.Series((U & np.isfinite(x)).sum(1) >= 6, s.days)); f = lambda q: f"{24300 * q.mean():+.0f}({q.mean() / q.std() * q.count() ** .5:+.1f})"; return f(g) + " | " + " ".join(f(g[a:b]) for a, b in (("2011", "2014"), ("2015", "2018"), ("2019", "2022"), ("2023", "2026")))
if __name__ == "__main__":
    print("top third less bottom third, % a year (t), all years | 2011-14 2015-18 2019-22 2023-26")
    for nm, x in X.items(): print(f"{nm:42s} wanted: {thirds(x, held)}"); print(f"{'':42s} all   : {thirds(x, pool)}", flush=True)
    trials("size", 2 * len(X), "size, turnover, waking liquidity and other splits among wanted names")
