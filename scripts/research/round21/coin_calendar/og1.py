"""OG fan token around Dota 2 matches of OG (OpenDota, start second of every game). Spot hourly bars. Short from the last full hour before the first game of a day; others = median of the football fan tokens at the same hours."""
import json; from cc import *
F = W / "fan"; px = {}
for f in F.glob("*.csv"):
    q = pd.read_csv(f, header=None, usecols=[0, 1]); q[0] = q[0].where(q[0] < 1e14, q[0] // 1000); px[f.stem] = q.drop_duplicates(0).set_index(0)[1]
P = np.log(pd.DataFrame(px)); P.index = pd.to_datetime(P.index, unit="ms", utc=True); P = P.resample("1h").first().ffill(limit=3); X = P.OG - P.BTC; oth = P[["PSG", "BAR", "JUV", "ATM", "ASR", "ACM"]].median(axis=1) - P.BTC
m = pd.DataFrame(json.load(open(D / "og/dota.json"))); m["t"] = pd.to_datetime(m.start_time, unit="s", utc=True); m = m.sort_values("t"); m = m[m.t > "2020-12-25"]; m["h"] = (m.t + pd.Timedelta("5min")).dt.floor("h"); m["win"] = m.radiant_win == m.radiant
e = m.groupby(m.t.dt.floor("D")).agg(h=("h", "first"), n=("win", "size"), w=("win", "mean"), lg=("league_name", "first"), opp=("opposing_team_name", "first")).reset_index(); e["gap"] = e.h.diff().dt.days; print(len(e), e.h.dt.year.value_counts().sort_index().to_dict())
for k in (-72, -24, -6, 3, 6, 12, 24, 48):
    for nm, S_ in (("og", X), ("dif", X - oth)): a = S_.reindex(e.h).values; b = S_.reindex(e.h + pd.Timedelta(hours=k)).values; e[f"{nm}{k}"] = (b - a) if k > 0 else a - b
def ln(g, t): print(f"{t:24s} n{len(g):4d} " + " ".join(f"{c} {100*g[c].mean():+.2f}({g[c].mean()/g[c].std()*g[c].notna().sum()**.5:+.1f})" for c in g if c[:2] in ("og", "di")))
ln(e, "all"); ln(e[e.gap >= 7], "first after a week off"); ln(e[e.lg.str.contains("International|Major|Riyadh|DreamLeague|ESL", na=False)], "big events"); ln(e[e["og-24"] > .03], "run-up > 3%"); ln(e[e.w > .5], "won"); ln(e[e.w < .5], "lost")
for y, g in e.groupby(e.h.dt.year): ln(g, str(y))
ti = e[e.lg.str.contains("International", na=False)]; print(ti.lg.value_counts().to_dict())
rng = np.random.default_rng(1); al = X.dropna().index[100:-100]; z = [np.nanmean([X.get(h + pd.Timedelta(hours=6), np.nan) - X.get(h, np.nan) for h in rng.choice(al, len(e))]) for _ in range(100)]; print("random hours, 6h mean", np.mean(z).round(5), "5th pct", np.quantile(z, .05).round(5))
