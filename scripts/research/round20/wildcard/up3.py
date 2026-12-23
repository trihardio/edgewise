"""Independent check of the upgrade fade: Bybit's own upgrade notices (page text), and which of them Binance never announced. Builds the joint event list (up_all.parquet)."""
from fades import *; r = []; miss = 0; MO = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
for f in sorted((D / "bybit/up").glob("*.txt")):
    t = f.read_text(encoding="utf8"); head, _, rest = t.partition("\n"); rel, title = head.split("\t", 1); rel = pd.Timestamp(int(rel), unit="ms", tz="UTC"); ds = []
    for m in re.finditer(r"([A-Z][a-z]{2})[a-z]* (\d{1,2}), (20\d\d),? (?:at )?(\d{1,2}):(\d\d) ?([AP]M)? ?\(?UTC", rest):
        if m[1] in MO and not re.search("suspend|deposit|withdraw", rest[max(0, m.start() - 60):m.start()]): ds.append(pd.Timestamp(int(m[3]), MO[m[1]], int(m[2]), tz="UTC") + pd.Timedelta(hours=int(m[4]) % 12 + 12 if m[6] == "PM" else int(m[4]) % 12 if m[6] else int(m[4]), minutes=int(m[5])))
    ds = [d for d in ds if pd.Timedelta(hours=1) < d - rel < pd.Timedelta(days=45)]; cs = sorted(coins(title), key=title.find)
    if not ds or not cs: miss += 1; continue
    for n, c in enumerate(cs):
        d = ds[n] if len(ds) == len(cs) else ds[0]; h = int(np.ceil((d - T0).total_seconds() / 3600)); i = base[c]
        if h < 300 or h + 13 > NH: continue
        o, _, v = arr(i)
        if not np.isfinite(o[[h, h - 72, h - 24]]).all(): continue
        r.append(dict(c=c, i=i, h=h, d=d, rel=rel, dv=24 * np.nanmean(v[h - 169:h - 1]), ru72=np.log(o[h] / o[h - 72]) - M[h] + M[h - 72], ru24=np.log(o[h] / o[h - 24]) - M[h] + M[h - 24], title=title[:70]))
b = pd.DataFrame(r).sort_values(["i", "h"]).drop_duplicates(["i", "h"]); b = b[(b.dv > 1e6)]; a = pd.read_parquet(D / "upfade_ev.parquet"); a["ven"] = "binance"; b["ven"] = "bybit"
b["both"] = [bool(((a.i == i) & ((a.h - h).abs() < 96)).any()) for i, h in zip(b.i, b.h)]; print("Bybit texts without coin or date", miss, "events", len(b), b.d.dt.year.value_counts().sort_index().to_dict(), "also on Binance", int(b.both.sum()))
def show(g, n):
    if len(g) < 8: return
    y = g.d.dt.year.values; xs_ = np.array([np.log(pd.Series(arr(int(i))[0][h:min(h + 96, NH - 1) + 1]).ffill().values[-1] / arr(int(i))[0][h]) - M[min(h + 96, NH - 1)] + M[h] for i, h in zip(g.i, g.h)]); k = pd.Series(xs_).groupby(g.h.values // 24).mean(); print(f"{n:28s} n {len(g):3d} against the average coin, 96 h {100*xs_.mean():+.2f}% (t {k.mean()/k.std()*len(k)**.5:+.1f}) med {100*np.median(xs_):+.1f} by year", {int(q): round(100 * xs_[y == q].mean(), 1) for q in np.unique(y)}); [print("    ", hg, " ".join(f"{H}h " + per(trades(g, H, hg), 0) for H in (24, 48, 96, 168))) for hg in ("majors", "alts")]
show(a, "Binance notices"); show(b, "Bybit notices"); show(b[~b.both], "Bybit only, never seen"); show(b[b.both], "on both"); q = b[~b.both]; show(q[q.dv > 1e7], "Bybit only, > $10M a day"); show(q[q.ru72 > 0], "Bybit only, after a rise")
j = pd.concat([a, b[~b.both]], ignore_index=True).sort_values(["i", "h"]); j = j[~((j.i == j.i.shift()) & (j.h - j.h.shift() < 48))].sort_values("h").reset_index(drop=True); j.to_parquet(D / "up_all.parquet"); print("joint list", len(j), j.d.dt.year.value_counts().sort_index().to_dict(), "coins", j.c.nunique(), "days", j.h.floordiv(24).nunique())
