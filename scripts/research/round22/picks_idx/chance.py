"""What a grade is worth, and whether last year's table told next year's truth. New grade: A = four or more of the six scores put the stock in the day's best 5%, B = three, C = one or two, D = none,
   F = none and one of the two lowest fifths of the learned 20-session score. Writes chance.json (for the app), chance.csv, calibration.csv."""
import json
from final import *
k = YR >= 2013; f = {h: M[f"f{h}"][k] for h in HS}; C6 = CNT[k]; Lk = L[k]; mo = np.repeat(MO[k][:, None], N, 1); yr = np.repeat(YR[k][:, None], N, 1); low = nz(pr(np.where(L, SC["ret"], np.nan)), nan=1.)[k] < .4
G = np.full(C6.shape, -1, "int8"); G[Lk] = 3; G[Lk & (C6 >= 1)] = 2; G[Lk & (C6 == 3)] = 1; G[Lk & (C6 >= 4)] = 0; G[Lk & (C6 == 0) & low] = 4; G[~np.isfinite(SC["ret"][k])] = -1; br = M["breadth"][k][:, None]; LET = "ABCDF"
def touch(x=.10):
    """+1: x up came before x down within 20 sessions of the buy (both on one day counts as down), -1: down first, 0: neither."""
    buy = np.load(D / "buyp.npy", mmap_mode="r"); H, Lw = np.load(D / "H.npy", mmap_mode="r"), np.load(D / "L.npy", mmap_mode="r"); o = np.zeros((N, T), "int8"); B = np.full((N, T), np.nan, "float32"); B[:, :-1] = buy[:, 1:]
    for s in range(1, 21):
        h = np.full((N, T), np.nan, "float32"); l = h.copy(); h[:, :-s] = H[:, s:]; l[:, :-s] = Lw[:, s:]; fr = o == 0
        with np.errstate(invalid="ignore"): dn = fr & (l <= B * (1 - x)); up = fr & ~dn & (h >= B * (1 + x))
        o[dn] = -1; o[up] = 1
    return o[:, T0:].T[k]
TC = touch()
def bad_good(x, y):
    """Hit rate in the worst and the best calendar year with 30 results or more: how far a told chance can miss."""
    q = pd.Series(x > 0).groupby(y).agg(["mean", "size"]); q = 100 * q["mean"][q["size"] >= 30]; return dict(up20_worst_year=q.min(), up20_best_year=q.max())
def cell(m):
    x = f[20][m]; g = np.isfinite(x); x = x[g]
    if len(x) < 60: return None
    j = np.broadcast_to(np.arange(N), m.shape)[m][g]; mm = mo[m][g]; tc = TC[m][g]; a = lambda h: f[h][m][np.isfinite(f[h][m])]; u = pd.Series(x).groupby(mm).mean()
    return dict(stock_days=len(x), stock_months=len(set(zip(j, mm))), stocks=len(set(j)), up5=100 * (a(5) > 0).mean(), up10=100 * (a(10) > 0).mean(), up20=100 * (x > 0).mean(), **bad_good(x, yr[m][g]), mean5=100 * a(5).mean(), mean10=100 * a(10).mean(), mean20=100 * x.mean(), median20=100 * np.median(x), win20=100 * x[x > 0].mean(), loss20=100 * x[x <= 0].mean(), low10=100 * np.quantile(x, .1), high90=100 * np.quantile(x, .9), plus10_first=100 * (tc == 1).mean(), minus10_first=100 * (tc == -1).mean(), t=u.mean() / u.std() * len(u) ** .5)
def table():
    rows = []
    for a in range(5):
        for nm, c in (("any", np.ones_like(br, bool)), ("weak (under 40% of stocks over their 50-day average)", br < .4), ("fair (40% or more)", br >= .4)): rows.append(dict(new_grade=LET[a], market=nm, **(cell((G == a) & c) or {})))
    rows.append(dict(new_grade="A and the app's entry fired", market="any", **(cell((G == 0) & M["fired"][k]) or {}))); rows.append(dict(new_grade="A or B and the app's entry fired", market="any", **(cell((G >= 0) & (G <= 1) & M["fired"][k]) or {}))); og = M["grade"][k]
    for a in range(5):
        for b, m in (("A or B", (G >= 0) & (G <= 1)), ("C", G == 2), ("D or F", G >= 3)): rows.append(dict(new_grade=f"app grade {LET[a]}, new grade {b}", market="any", **(cell(M["listed"][k] & (og == a) & m) or {})))
    rows += [dict(new_grade="every liquid stock", market=n, **(cell(np.isfinite(f[20]) & Lk & c) or {})) for n, c in (("any", np.ones_like(br, bool)), ("weak", br < .4), ("fair", br >= .4))] + [dict(new_grade=f"app grade {LET[a]}", market="any", **(cell(M["listed"][k] & Lk & (og == a)) or {})) for a in range(5)]
    r = pd.DataFrame(rows).dropna(subset=["stock_days"]); r.round(2).to_csv(ME / "chance.csv", index=False); print(r.drop(columns=["stocks", "mean5", "mean10", "low10", "high90"]).round(1).to_string(index=False)); return r
def calib():
    rows = []; endlab = np.arange(k.sum())
    for Y in range(2016, 2027):
        a = np.searchsorted(YR[k], Y) - 22
        for g in range(5):
            tr = f[20][(G == g) & (endlab[:, None] < a)]; te = f[20][(G == g) & (yr == Y)]; tr, te = tr[np.isfinite(tr)], te[np.isfinite(te)]
            if len(tr) > 100 and len(te) > 20: rows.append(dict(year=Y, grade=LET[g], n=len(te), said_up=100 * (tr > 0).mean(), was_up=100 * (te > 0).mean(), said_mean=100 * tr.mean(), was_mean=100 * te.mean()))
    c = pd.DataFrame(rows); c.round(2).to_csv(ME / "calibration.csv", index=False); p = c.pivot(index="year", columns="grade"); print(pd.concat([p["was_up"].round(0).add_prefix("up "), p["was_mean"].round(1).add_prefix("mean ")], axis=1).to_string()); print("said before the last year:", c[c.year == 2026][["grade", "said_up", "said_mean"]].round(1).to_dict("records"))
    e = c.assign(d=(c.said_up - c.was_up)); print("miss of the told chance, points: mean abs", e.d.abs().mean().round(1), "bias", e.d.mean().round(1), "by grade", e.groupby("grade").d.agg(lambda x: x.abs().mean()).round(1).to_dict()); print("years in which A beat D:", int((p["was_mean"]["A"] > p["was_mean"]["D"]).sum()), "of", len(p), "| hit rate A over D:", int((p["was_up"]["A"] > p["was_up"]["D"]).sum()), "| F under D:", int((p["was_mean"]["F"] < p["was_mean"]["D"]).sum()))
def live():
    q = pd.read_parquet(D / "live_picks.parquet"); q = q[(q.kind == "swing") & (q.day >= "2026-11-27")]; nm = np.load(D / "names.npy"); o = top(NEW, L); g6 = np.full((T - T0, N), -1, "int8"); g6[k] = G; q["i"] = days[T0:].get_indexer(q.day); q = q[q.i >= 0]; at = {n: j for j, n in enumerate(nm)}; q["new"] = [LET[g6[i, at[t]]] if t in at and g6[i, at[t]] >= 0 else "-" for i, t in zip(q.i, q.t)]
    print("his Brief picks by the NEW grade, 5 sessions later:", q.dropna(subset=["f5"]).groupby("new").f5.agg(["size", lambda x: round(100 * x.mean(), 1), lambda x: round(100 * (x > 0).mean())]).T.to_string())
    for h in (5, 10): i = sorted(q.i.unique()); a = res(o, M[f"f{h}"])[i]; b = q[q.n < 3].groupby("i")[f"f{h}"].mean().reindex(i).to_numpy(); r = np.array([np.nanmean(np.where(L[d], M[f"f{h}"][d], np.nan)) if np.isfinite(M[f"f{h}"][d]).any() else np.nan for d in i]); s = np.isfinite(a) & np.isfinite(b); print(h, "sessions:", int(s.sum()), "days | new three", round(100 * a[s].mean(), 1), "| the Brief's first three", round(100 * b[s].mean(), 1), "| random liquid", round(100 * r[s].mean(), 1))
    for d in (-1, -6, -11): t = o[d]; print(str(days[d])[:10], [(nm[j], LET[g6[d, j]], int(CNT[d, j]), round(float(M["f5"][d, j]) * 100, 1)) for j in t], "breadth", round(float(M["breadth"][d]), 2))
if __name__ == "__main__":
    r = table(); calib(); live(); j = {"what": "20 sessions after buying at the next open, after 0.15% and 0.25% fees and one tick a side; liquid stocks (Rp 1 bn a day, Rp 60 or more), 2013 to 2026", "rows": json.loads(r.round(1).to_json(orient="records"))}; (ME / "chance.json").write_text(json.dumps(j, indent=1), encoding="utf-8")
