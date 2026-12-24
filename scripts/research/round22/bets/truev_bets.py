"""TruEV: chance of every strike from copper (palladium, platinum), learned on earlier days only, against Kalshi's hourly quotes. truev_bets.py REFHOUR(UTC)"""
import json
from scipy.stats import norm
from lib import *
HR = int(sys.argv[1]); MK = R21 / "data/mk"; m = {x["t"]: x for f in glob.glob(f"{MK}/KXTRUEV_*.json") for l in open(f) if l.strip() for x in json.loads(l)["m"]}
x = pd.DataFrame(m.values()); x["x"] = pd.to_numeric(x.x.astype(str).str.replace(",", ""), errors="coerce"); x["d"] = pd.to_datetime(x.e.str.split("-").str[1], format="%y%b%d"); v = np.log(x.groupby("d").x.median().dropna())
h = np.log(pd.read_parquet(D / "data/hg_1h.parquet")[["HG=F", "PA=F", "PL=F"]].dropna(how="all").ffill()); h.columns = ["cu", "pa", "pl"]; hh = h.reindex(pd.date_range(h.index[0].ceil("h"), h.index[-1], freq="h").union(h.index)).ffill(); full = pd.date_range(h.index[0].ceil("h"), "2026-12-25", freq="h"); hh = hh.reindex(full).ffill(); live = pd.Series(h.index.floor("h")).drop_duplicates(); live = pd.Series(1., live).reindex(full).fillna(0.)
ref = lambda d, H=HR: hh.reindex(d + pd.Timedelta(hours=H)); dd = pd.DataFrame(ref(v.index).to_numpy(), v.index, hh.columns); y = v.diff(); X = dd.diff(); one = v.index.to_series().diff() <= pd.Timedelta(days=4); X, y = X[one].dropna(), y[one]; y = y.reindex(X.index)
q = pd.read_csv(D / "data/pk/KXTRUEV.tsv", sep="\t", names=["t", "ts", "bid", "ask", "bidh", "bidl", "askh", "askl", "pl_", "ph", "pm", "vol", "oi"]).drop_duplicates(["t", "ts"]); q = q.merge(x[["t", "d", "f", "r"]], on="t"); q["yes"] = (q.r == "yes") * 1.; q["at"] = pd.to_datetime(q.ts, unit="s"); q["tau"] = ((q["at"] - q.d).dt.total_seconds() / 3600).round().astype(int); q = q.sort_values(["t", "ts"]); g = q.groupby("t"); same = g.ts.shift(-1) == q.ts + 3600
for c in ("bid", "ask", "vol"): q[c + "1"] = g[c].shift(-1).where(same)
A = []
for d in y.index[25:]:
    tr = y.index < d; Z = np.c_[X[tr]]; w = np.linalg.solve(Z.T @ Z + 1e-5 * np.eye(3), Z.T @ y[tr]); e = y[tr] - Z @ w; s0 = np.sqrt((e ** 2).mean()); cr = hh.loc[d - pd.Timedelta(days=20):d, "cu"].diff(); lv = live.loc[cr.index] > 0; sh = np.sqrt((cr[lv] ** 2).mean()); z = q[q.d == d].copy()
    if z.empty: continue
    last = v.index[v.index < d][-1]; p0 = ref(pd.DatetimeIndex([last])).to_numpy()[0]; now = hh.reindex(np.minimum(z["at"].dt.floor("h"), d + pd.Timedelta(hours=HR))).to_numpy(); left = np.array([live.loc[a + pd.Timedelta(hours=1):d + pd.Timedelta(hours=HR)].sum() for a in z["at"].dt.floor("h")]) if d.dayofweek < 5 else np.zeros(len(z))
    F = v[last] + (now - p0) @ w; s = np.sqrt(s0 ** 2 + (w[0] * sh) ** 2 * left); z["P"] = norm.cdf((F - np.log(z.f)) / s); z["F"], z["s"], z["w0"] = np.exp(F), s, w[0]; z["we"] = d.dayofweek >= 5; A.append(z)
j = pd.concat(A, ignore_index=True); j["c"] = j.d; j["k"] = j.tau; j["mid"] = (j.bid + j.ask) / 2; j["coin"] = np.where(j.we, "weekend", "weekday"); j.to_parquet(D / "data/truev_panel.parquet"); print("days", j.d.nunique(), j.d.min().date(), j.d.max().date(), "last weights", np.round(w, 2), "resid sd %", round(100 * s0, 2), "copper hour sd %", round(100 * sh, 2))
two = j[(j.bid > 0) & (j.ask < 1)]; print("log loss by hour: quote / copper / rows"); print(two.groupby("tau").apply(lambda g: pd.Series({"quote": loss(g.mid, g.yes).mean(), "copper": loss(g.P, g.yes).mean(), "n": len(g), "spread": (g.ask - g.bid).mean()})).round(3).T.to_string())
for a, b in ((1, 12), (13, 18), (19, 23), (24, 29), (13, 29)):
    z = j[j.k.between(a, b)]
    for ed in (.02, .05, .1): line(f"hours {a}-{b} edge {ed}", bets(z, ed, p="P"), "coin")
    line("   edge 0.05 an hour later", bets(z, .05, p="P", late=True), "coin")
b = bets(j[j.k.between(13, 29)], .05, p="P"); b["mo"] = b.d.dt.month; line("hours 13-29 edge 0.05 by month", b, "mo"); line("   by side", b, "side"); line("   by price", b.assign(q=pd.cut(b.cost, [0, .1, .3, .5, .7, .9, 1])), "q"); print("contracts traded in the next hour, median", b.vol1.median(), "share with none", round((b.vol1.fillna(0) == 0).mean(), 2))
