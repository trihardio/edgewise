"""The layer pick on the round 19 lab's frozen fact targets: rank on the old live book's past, live pick against best two."""
from fm import *
tr = trend(); H = layers(old_live(), tr)
past = {k: account([w], [BAND[k]], "2020-09-01").ret for k, w in H.items()}; rank = {}
for y in range(2022, 2028):
    s = {k: v["2020-09-01":f"{y - 1}-12-31"] for k, v in past.items()}; s = {k: v.mean() / v.std() * 365 ** .5 for k, v in s.items()}
    rank[y] = sorted(s, key=s.get, reverse=True); print(y, {k: round(s[k], 3) for k in rank[y]})
T = pd.read_parquet(ROOT / "scripts/research/round19/flowbook/data/T_blind_t2.parquet"); T.columns = [c[8:] for c in T]
T = T.reindex(index=idx, columns=cols).fillna(0).astype(float); L = layers(T, tr)


def chain(j):
    w = np.zeros((len(idx), len(cols))); b = {}
    for y in range(2022, 2027):
        a, z = (idx.searchsorted(pd.Timestamp(f"{v}-01-01", tz="UTC")) - 1 for v in (y, y + 1)); z = None if y == 2026 else z
        w[a:z] = L[rank[y][j]].to_numpy()[a:z]; b[y] = BAND[rank[y][j]]
    return w, b


w1, b1 = chain(0); w2, b2 = chain(1); R = {}
show = lambda n, f: print(f"{n:24}", stats(f.ret), "turn", round(f.turn.mean(), 3), "gross", round(f.gross.mean(), 2), flush=True)
for cm in (1, 2):
    R["live", cm] = account([w1], [b1], cmult=cm); R["two", cm] = account([w1, w2], [b1, b2], cmult=cm)
    for k in ("live", "two"): show(f"{k} {cm}x", R[k, cm])
for k in NAMES: R[k, 1] = account([L[k]], [BAND[k]]); show("always " + k, R[k, 1])
show("two, band on the account", account([w1, w2], [.002, .002], whole=True)); show("two, no band", account([w1, w2], [0, 0]))
show("all four", account([L[k] for k in NAMES], [BAND[k] for k in NAMES]))
show("live a day late", account([w1], [b1], lag=2)); show("two a day late", account([w1, w2], [b1, b2], lag=2))
s, v = R["two", 1].ret, R["live", 1].ret; d = s - v
print("gain a year", round(d.mean() * 36500, 2), "weekly t", weekly_t(d), "boot", boot(d), "by year", (d.groupby(d.index.year).sum() * 100).round(1).to_dict())
m = (R["trend", 1].ret + R["trend+vt", 1].ret) / 2; print("two against the mean of both layers", round((s - m).mean() * 36500, 2))
d = s * v.std() / s.std() - v; print("gain at equal swings", round(d.mean() * 36500, 2), weekly_t(d), boot(d))
pd.DataFrame({f"{a}_{b}": f.ret for (a, b), f in R.items()}).to_csv(HERE / "data/fm_a.csv")
lab = pd.read_csv(ROOT / "scripts/research/round23/all_versions/returns_flow_machine_two_layers.csv", index_col=0, parse_dates=True).iloc[:, 0]
lab.index = lab.index.tz_localize("UTC") if lab.index.tz is None else lab.index
q = lab.reindex(s.index); print("against the lab: corr", round(q.corr(s), 4), "lab sum", round(q.sum() * 100, 1), "mine", round(s.sum() * 100, 1))
