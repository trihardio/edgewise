"""Company A files something. What does its business-group sibling (or its learned twin) do over the next 20 and 60 sessions? Every frequent disclosure class, 2023-07 on. A sibling is compared with itself: its own average over the same calendar year."""
from ln import *
from groups import table
import glob
p = load("2023-01-02", ("O", "Cf", "U", "v20", "R")); idx, pos, U = p["idx"], p["pos"], p["U"]; T, N = U.shape
x = pd.concat([pd.read_parquet(f, columns=["TglPengumuman", "code", "JudulPengumuman"]) for f in sorted(glob.glob(str(R19 / "events/data/idx_ann/*.parquet")))]); x = x[x.code.isin(pos)]; x["t"] = pd.to_datetime(x.TglPengumuman); x["n"] = x.JudulPengumuman.str.lower().str.replace(r"[\d/]+", "#", regex=True).str.strip()
KW = {"#accounts plan": "rencana penyampaian laporan keuangan", "#rights issue": "hmetd|rights issue", "#takeover": "pengambilalihan", "#tender offer": "penawaran tender", "#affiliate deal": "transaksi afiliasi|benturan kepentingan", "#material deal": "transaksi material", "#private placement": "tanpa hmetd|tanpa memberikan hak", "#split": "stock split|pemecahan", "#buyback": "pembelian kembali", "#unusual": "volatilitas", "#egm": "rapat umum pemegang saham luar biasa", "#stake": "kepemilikan saham.*5%|laporan kepemilikan", "#bonds": "obligasi", "#dividend": "dividen", "#unusual2": "tidak biasa|uma", "#contract": "kontrak", "#rename": "perubahan nama", "#subsidiary": "anak perusahaan|entitas anak"}
S = {k: x.n.str.contains(v, regex=True) for k, v in KW.items()} | {n: x.n == n for n in x.n.value_counts().index[:50]}
g = table(); g = g[(g.b > "2023-07-01") & g.code.isin(pos)]; sib = {c: set() for c in g.code}; [sib[a].update(set(q.code) - {a}) for _, q in g.groupby("g") for a in q.code]
z = np.load(D / "twin.npz"); TW, CR = z["TW"][-T:], z["CR"][-T:]; F = {h: exc(p, np.clip(fwd(p, h), -.8, 1.5)) for h in (20, 60)}; yr = np.asarray(idx.year); own = {h: np.vstack([np.nanmean(np.where((yr == y)[:, None] & U, F[h], np.nan), 0) for y in range(2023, 2027)])[yr - 2023] for h in F}; rows = []
for k, m in S.items():
    q = x[m].sort_values("t"); q = q[~(q.groupby("code").t.diff() < pd.Timedelta("60D"))]
    if len(q) < 30: continue
    ti = idx.searchsorted(q.t.dt.normalize().astype("datetime64[ns]"), "right") - 1                                       # last session whose close is before the filing is acted on: next open
    for kind in ("group", "twin"):
        e = {(t, pos[b]) for t, a in zip(ti, q.code) for b in (sib.get(a, ()) if kind == "group" else ([p["cols"][TW[t, pos[a]]]] if TW[t, pos[a]] >= 0 and CR[t, pos[a]] > .35 else [])) if 0 < t < T - 21 and U[t, pos[b]]}
        if len(e) < 30: continue
        e = np.array(sorted(e)); r = [k[:44], kind, len(e), len(set(e[:, 0]))]
        for h in F: v = F[h][e[:, 0], e[:, 1]]; o = v - own[h][e[:, 0], e[:, 1]]; c = pd.Series(o).groupby(np.asarray(idx.to_period("M")[e[:, 0]])).mean(); r += [100 * np.nanmean(v), 100 * np.nanmean(o), c.mean() / c.std() * c.notna().sum() ** .5]
        rows.append(r)
R = pd.DataFrame(rows, columns="cls kind n days x20 own20 t20 x60 own60 t60".split()); R.to_csv(D / "spill.csv", index=False)
for kind in ("group", "twin"): a = R[R.kind == kind].sort_values("t20"); print(kind, len(a), "classes; t20 5/50/95%", a.t20.quantile([.05, .5, .95]).round(1).tolist()); print(a.tail(9).round(1).to_string(index=False, header=False)); print(a[a.cls.str.contains("accounts|takeover")].round(1).to_string(index=False, header=False))
log("g2_spill", len(R), "disclosure spill-over to siblings and twins")
