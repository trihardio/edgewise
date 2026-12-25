"""Special situations from the exchange's notice titles (July 2023 on): rights issues announced and finished, tender offers, buybacks, capital repaid. Next open to the open h sessions later, over the average liquid stock (known list of the evening before), all days and weak days."""
import sys, pathlib; sys.dont_write_bytecode = True
from recovery import *
sys.path.insert(0, str(RR / "round19/review_events")); import idx as ev
a = ev.feed(); s = setup(); pos = {n[:4]: j for j, n in enumerate(s.names)}; a = a[a.code.isin(pos)]; low = a.title.str.lower(); T = s.T; print("notices", len(a), a.t.min().date(), a.t.max().date())
no = low.str.contains("tanpa hmetd|tanpa hak memesan|non hmetd"); hm = low.str.contains("hmetd|hak memesan efek|rights issue|right issue") & ~no; end = low.str.contains("hasil|realisasi|penjatahan|pelaksanaan pembelian|laporan pelaksanaan|selesai|berakhir")
S = {"rights issue, any": hm, "rights issue, finished": hm & end, "placement without rights": no, "tender offer": low.str.contains("tender"), "tender offer, result": low.str.contains("tender") & end, "buyback": low.str.contains("pembelian kembali|buyback|buy back"), "buyback, plan": low.str.contains("pembelian kembali|buyback|buy back") & low.str.contains("rencana|keterbukaan"), "capital change or merger": low.str.contains("penggabungan|akuisisi|pengambilalihan")}
O = pd.DataFrame(np.where(s.a["tr"], s.a["O"], np.nan)).ffill(limit=60).to_numpy(); v = np.asarray(s.a["v20"], float)
d0 = s.days.searchsorted(a.t.dt.normalize() + pd.to_timedelta((a.t.dt.hour >= 16).astype(int), "D")); a = a.assign(d=d0, j=a.code.map(pos))
for n, m in S.items():
    e = a[m.to_numpy()].sort_values("d"); e = e[(e.groupby("j").d.diff().fillna(999) > 60) & (e.d < T - 2)]; e = e[[v[d, j] >= 5e8 for d, j in zip(e.d, e.j)]]; o = [f"{n:26s} n {len(e):4d}"]
    for h in (5, 20, 60):
        g = [(d, np.clip(O[d + 1 + h, j] / O[d + 1, j] - 1, -.9, 2) - np.nanmean(np.clip(O[d + 1 + h, s.pool[d]] / O[d + 1, s.pool[d]] - 1, -.9, 2)), O[d + 1 + h, j] / O[d + 1, j] - 1, s.br_[d] < .4) for d, j in zip(e.d, e.j) if d + 1 + h < T]
        if len(g) < 10: continue
        g = pd.DataFrame(g, columns=["d", "x", "r", "weak"]).dropna(); w = g[g.weak]; o.append(f"{h}: {100 * g.x.mean():+.1f}% t {g.x.mean() / g.x.std() * len(g) ** .5:+.1f}, median {100 * g.x.median():+.1f} | weak days {len(w)}: own return {100 * w.r.mean():+.1f}% t {w.r.mean() / w.r.std() * len(w) ** .5:+.1f}")
    print(" || ".join(o), flush=True)
