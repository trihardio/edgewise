"""Flag tables on the engine's grid (T x N, known at the close of row t). flags.py -> data/flag_*.npy
growth, broad, cheap, quality: rank (0..1) of the latest report among the reports of the 60 sessions before it; nan = no report within 130 sessions.
bond: notices of a coming maturity or redemption (2023-07 on). due: a listed debt paper of the company leaves the KSEI file, dated by its contract (2010 on). mgmt: notices of changed directors."""
from eng import *
s = D("new"); pos = {n: j for j, n in enumerate(s.names)}; T, N = s.T, s.N; dd = s.days
def day(t): return dd.searchsorted(pd.DatetimeIndex(t).normalize())                      # first session on or after the date; the fill is the next open
e = pd.read_parquet(RR / "round21/idx_reports/data/scored_2026.parquet"); e = e[e.code.isin(pos)].sort_values("time"); print("reports", len(e), e.time.min(), e.time.max())
for k in ("growth", "broad", "cheap", "quality"):
    m = np.full((T, N), np.nan, "float32"); t = day(e.time); j = e.code.map(pos).to_numpy(); v = e["r_s_" + k].to_numpy("float32")
    for a, b, x in zip(t, j, v):
        if a < T: m[a:min(a + 130, T), b] = x                                             # a later report overwrites
    np.save(ME / f"data/flag_{k}.npy", m); y = s.yr; print(k, "share of pool with a rank", {Y: round(float(np.isfinite(m[y == Y][:, :])[np.array(s.g('pool')[y == Y])].mean()), 2) for Y in range(2019, 2027)})
a = pd.concat([pd.read_parquet(f, columns=["TglPengumuman", "code", "JudulPengumuman"]) for f in sorted((RR / "round19/events/data/idx_ann").glob("*.parquet"))], ignore_index=True); a["t"] = pd.to_datetime(a.TglPengumuman); a["code"] = a.code.str.strip(); a = a[a.code.isin(pos)]; low = a.JudulPengumuman.str.lower()
G = {"bond": low.str.contains(r"jatuh tempo.*(?:obligasi|sukuk|mtn|efek)|(?:informasi )?pelunasan (?:efek|obligasi|sukuk|mtn|pokok)|kesiapan dana") & ~low.str.contains("hmetd|penambahan modal"), "mgmt": low.str.contains(r"perubahan pengurus|perubahan anggota direksi|pengunduran diri|perubahan komite|perubahan corporate secretary|perubahan.*komisaris"), "board": low.str.contains(r"perubahan pengurus|perubahan anggota direksi|pengunduran diri (?:anggota )?(?:direksi|direktur|komisaris)|perubahan.*dewan komisaris")}
R = [a[m][["code", "t"]].assign(kind=k) for k, m in G.items()]; R = pd.concat(R); R["d"] = day(R.t + pd.to_timedelta((R.t.dt.hour >= 16).astype(int), "D")); R["j"] = R.code.map(pos); R = R[R.d < T].drop_duplicates(["kind", "code", "d"]); R.to_parquet(ME / "data/notices.parquet"); print(R.groupby("kind").agg(n=("d", "size"), stocks=("code", "nunique")).to_string())
# contract maturities from the KSEI month-end files
k = pd.read_parquet(ME / "data/ksei_debt.parquet"); k = k[k.num > 0]; files = np.sort(k["asof"].unique()); g = k.groupby("Code").agg(first=("asof", "min"), last=("asof", "max"), num=("num", "max"), type=("type", "first")).reset_index(); g["code"] = g.Code.str[:4]; g = g[g.code.isin(pos)]
g["gone"] = [files[np.searchsorted(files, x, side="right")] if x < files[-1] else np.datetime64("NaT") for x in g["last"].values]; g["life"] = (pd.to_datetime(g.gone) - g["first"]).dt.days / 365.25
print("papers of listed companies", len(g), "companies", g.code.nunique(), "gone", g.gone.notna().sum()); q = g[g.gone.notna() & (g["first"] > pd.Timestamp(files[0]))]; print("life in years, share within 0.12 of a round term:", round(float((np.min([abs(q.life.to_numpy() - x) for x in (1.02, 2, 3, 4, 5, 6, 7, 10)], 0) < .12).mean()), 2), q.life.round(0).value_counts().head(8).to_dict())
g.to_parquet(ME / "data/debt_papers.parquet"); print(g.code.value_counts().head(20).to_dict())
