"""Hourly fair value of the TruEV index (log level F, spread s) for every index day, learned on earlier days only."""
import json
from scipy.stats import norm
from lib import *
MK = R21 / "data/mk"
def markets():
    m = {x["t"]: x for f in glob.glob(f"{MK}/KXTRUEV_*.json") for l in open(f) if l.strip() for x in json.loads(l)["m"]}; x = pd.DataFrame(m.values()); x["x"] = pd.to_numeric(x.x.astype(str).str.replace(",", ""), errors="coerce"); x["d"] = pd.to_datetime(x.e.str.split("-").str[1], format="%y%b%d"); x["yes"] = (x.r == "yes") * 1.; return x
def copper(cols=("HG=F", "PA=F", "PL=F")):
    h = np.log(pd.read_parquet(D / "data/hg_1h.parquet")[list(cols)].dropna(how="all").ffill()); full = pd.date_range(h.index[0].ceil("h"), "2026-12-25", freq="h"); live = pd.Series(1., pd.Series(h.index.floor("h")).drop_duplicates()).reindex(full).fillna(0.); return h.reindex(full.union(h.index)).ffill().reindex(full), live
def fair(v, HR=22, cols=("HG=F", "PA=F", "PL=F"), first=25, lam=1e-5, shuffle=None, known=15):
    """v: log index by day. Rows: day, hour tau (0..29), F, s. The value of the day before counts from hour known on; until then the one before it is used. shuffle: a random generator that hands the days' copper paths to other days (luck check)."""
    hh, live = copper(cols); R = pd.DataFrame(hh.reindex(v.index + pd.Timedelta(hours=HR)).to_numpy(), v.index); X = R.diff(); y = v.diff(); ok = (v.index.to_series().diff() <= pd.Timedelta(days=4)).to_numpy(); X, y = X[ok].dropna(), y[ok]; y = y.reindex(X.index); out = []; T = np.arange(0, 30); days = list(y.index); swap = dict(zip(days, shuffle.permutation(days))) if shuffle is not None else {}
    for d in days[first:]:
        tr = y.index < d; Z = X[tr].to_numpy(); w = np.linalg.solve(Z.T @ Z + lam * np.eye(Z.shape[1]), Z.T @ y[tr].to_numpy()); s0 = np.sqrt(((y[tr] - Z @ w) ** 2).mean()); c = hh.iloc[:, 0].loc[d - pd.Timedelta(days=20):d - pd.Timedelta(hours=1)].diff(); lv = live.reindex(c.index) > 0; sh = np.sqrt((c[lv] ** 2).mean())
        u = pd.Timestamp(swap.get(d, d)); last = v.index[v.index < d][-1]; lu = v.index[v.index < u][-1]; now = hh.reindex(np.minimum(u + pd.to_timedelta(T, unit="h"), u + pd.Timedelta(hours=HR))).to_numpy(); left = np.array([live.reindex(pd.date_range(d + pd.Timedelta(hours=int(t) + 1), d + pd.Timedelta(hours=HR), freq="h")).sum() for t in T])
        l2, u2 = v.index[v.index < last][-1], v.index[v.index < lu][-1]; k = T >= known; F1 = v[last] + (now - R.loc[lu].to_numpy()) @ w; F2 = v[l2] + (now - R.loc[u2].to_numpy()) @ w
        out.append(pd.DataFrame({"d": d, "tau": T, "F": np.where(k, F1, F2), "s": np.sqrt(np.where(k, 1, 2) * s0 ** 2 + (w[0] * sh) ** 2 * left), "w": w[0], "s0": s0}))
    return pd.concat(out, ignore_index=True)
def quotes_(x):
    q = pd.read_csv(D / "data/pk/KXTRUEV.tsv", sep="\t", names=["t", "ts", "bid", "ask", "bidh", "bidl", "askh", "askl", "tl", "th", "tm", "vol", "oi"]).drop_duplicates(["t", "ts"]).merge(x[["t", "d", "f", "yes"]], on="t"); q["tau"] = ((pd.to_datetime(q.ts, unit="s") - q.d).dt.total_seconds() / 3600).round().astype(int); q = q.sort_values(["t", "ts"]); g = q.groupby("t"); same = g.ts.shift(-1) == q.ts + 3600
    for c in ("bid", "ask", "vol", "tl", "th"): q[c + "1"] = g[c].shift(-1).where(same)
    q["c"], q["k"] = q.d, q.tau; return q
def chance(q, f): z = q.merge(f, on=["d", "tau"]); z["P"] = norm.cdf((z.F - np.log(z.f)) / z.s); z["mid"] = (z.bid + z.ask) / 2 if "bid" in z else np.nan; return z
def index(x): return np.log(x.groupby("d").x.median().dropna())
