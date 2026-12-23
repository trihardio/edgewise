"""The round 19 reviewer's own rebuild of the Flow Machine (its 65 facts, its simulator, the lab's layer years: the 30.7% shown in the app),
on repaired positioning facts. rev.py base | mask | strict | drop. Facts come from its machine.py, run as written up to the ranks."""
import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, "../../round19/review_flowbook")
from rv import *
mode = sys.argv[1]
POS = lambda k: k.startswith(("oi", "net/oi", "ls", "tta"))  # noqa: E731
u100 = uni(100)
ok = u100
if mode in ("mask", "strict"):
    mem = json.loads(open(R + "data/cache/binance_vision/perp_members_100.json").read()); ms = idx.strftime("%Y-%m")
    now = pd.DataFrame([[c in mem.get(m, ()) for c in cols] for m in ms.unique()], ms.unique(), cols)
    ok = u100 & (now & now.shift(1, fill_value=False) if mode == "strict" else now).loc[ms].set_axis(idx)


class Facts(dict):
    """Keeps ranks, and raw values only where machine.py reads them again: 65 raw facts would need 900 MB."""
    raw = {}

    def __setitem__(self, k, v):
        if k in ("ls7", "ls30", "tta7", "tta30", "ls1", "tta1"): self.raw[k] = v
        super().__setitem__(k, rank(v.where(ok if POS(k) else u100)).astype("float32"))

    def __getitem__(self, k):
        return self.raw[k] if k in self.raw else super().__getitem__(k)


src = open("../../round19/review_flowbook/machine.py").read().split('print(len(F), "facts")')[0].replace("F = {}", "F = Facts()").replace("from rv import *", "")
exec(src)
rk = {k: dict.__getitem__(F, k) for k in F}; F.raw.clear()
bk = pd.read_parquet(D + "facts.parquet"); assert list(bk) == list(rk)
if mode == "drop":
    rk = {k: v for k, v in rk.items() if not POS(k)}; bk = bk[list(rk)]


def day_(score, q):  # rv.day on a window of days
    k = score.rank(axis=1, pct=True); i = inv.loc[score.index]; a, b = i.where(k > 1 - q), i.where(k <= q)
    w = .5 * a.div(a.sum(axis=1), axis=0).fillna(0) - .5 * b.div(b.sum(axis=1), axis=0).fillna(0)
    return w.mul((score.notna().sum(axis=1) >= 15).astype(float), axis=0)


cum = Oret.to_numpy() - np.nan_to_num(P["fpnl"].to_numpy())[:-1]
new = bk.copy(); gap = 0
for k in [k for k in rk if POS(k)]:
    v = rk[k]; w = sum(day_(v.where(uni(t)), .2) for t in (40, 80)) / 2; W = w.rolling(10, min_periods=1).mean().to_numpy()
    b = pd.Series((W[:-2] * cum[1:]).sum(axis=1), idx[1:-1]); new[k] = b.where(v.notna().any(axis=1).shift(1, fill_value=False).reindex(b.index))
    gap = max(gap, float((new[k] - bk[k]).abs().max()))
print(mode, len(rk), "facts,", sum(map(POS, rk)), "from the positioning files; largest change in a past book's day", f"{gap:.1e}")
bk, HW, T0 = new, {5: 1 / 6, 7: 1 / 4, 10: 1 / 6, 14: 1 / 4, 20: 1 / 6}, np.zeros((len(idx), len(cols)))
for y in range(2022, 2027):
    cut = pd.Timestamp(f"{y}-01-01", tz="UTC"); past = bk.loc["2020-09":][lambda x: x.index < cut]
    t = past.mean() / past.std() * past.count() ** .5; keep = t[(past.count() > 180) & (t.abs() > 2)]
    a, b = idx.searchsorted(cut) - 40, idx.searchsorted(cut.replace(year=y + 1)); win = slice(a, b)
    sc = sum(np.sign(s) * rk[k].iloc[win].fillna(0) for k, s in keep.items()).where((u100 & C.notna()).iloc[win]); w = 0
    for top in (40, 80, 100):
        z = sc.where(uni(top).iloc[win])
        for q in QS:
            d = day_(z, q); w = w + sum(v * d.rolling(n, min_periods=1).mean() for n, v in HW.items()) / 9
    sel = (idx >= cut - pd.Timedelta(days=1)) & (idx < cut.replace(year=y + 1) - pd.Timedelta(days=1))
    T0[sel] = w.reindex(idx).to_numpy()[sel]
    print(" ", y, len(keep), "facts kept, of the positioning ones:", " ".join(("+" if keep[k] > 0 else "-") + k for k in keep.index if POS(k)))
X = pd.DataFrame(T0, idx, cols); Q = pd.read_parquet(D + "trend.parquet"); lp = {2022: "t", 2023: "t", 2024: "tv", 2025: "tv", 2026: "t"}
out = pd.DataFrame(0., idx, cols); y = pd.Series(idx.year, idx).shift(-1).ffill()
for lay in ("t", "tv"):
    Z = voltarget(X + Q)[0] if lay == "tv" else X + Q
    m = y.map(lp).eq(lay).to_numpy(); out[m] = Z[m]
for nm, Z in (("alone", X), ("layered", out)):
    f = simulate(Z, "2022-01-01"); s = stats(f.ret); print(" ", nm, float(s["cagr"]), float(s["sharpe"]), float(s["dd"]), s["years"])
f.ret.rename("ret").rename_axis("date").to_csv(f"data/returns_reviewer_{mode}.csv")
