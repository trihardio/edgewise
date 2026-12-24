"""How much of it is Nasdaq? Proxy: a four-letter ticker on the date (Form 4s), checked on names whose Nasdaq listing certificate (CERTNAS) is on file. Chain on those only, and on the rest; reverse splits by year"""
from final import *
import misc_rs
tk = pd.read_parquet(F19 / "tk.parquet"); tk["j"] = tk.cik.map(JX); tk = tk.dropna(subset=["j"]); tk["len"] = tk.tk.str.replace("[^A-Z]", "", regex=True).str.len(); four = tk.sort_values("n").groupby("j").len.last(); L4 = np.zeros(N, bool); L4[four.index[four.values == 4].astype(int)] = True
c_ = duckdb.sql(f"select distinct cik, form from '{F19}/idx.parquet' where form in ('CERTNAS','CERTNYS')").df(); c_["j"] = c_.cik.map(JX); c_ = c_.dropna(); print("four letters among Nasdaq certificates %.2f, among NYSE certificates %.2f" % (L4[c_[c_.form == "CERTNAS"].j.astype(int)].mean(), L4[c_[c_.form == "CERTNYS"].j.astype(int)].mean()))
e, r = tables(); z = np.load(W / "final_grid.npz"); G, I_ = z["G"].astype("f8"), z["I"].astype("f8"); x, i, c = roll(G, I_); only = set(np.concatenate(list(c.values())))
for nm, f in (("four letters (Nasdaq)", lambda d: d[L4[d.j.values]]), ("others (NYSE, American)", lambda d: d[~L4[d.j.values]])): a, b = f(e), f(r); g, iv, _ = grid(a, b, only); y, w, _ = roll(g, iv, ch=c); line(nm, y, w); s = st(hedged(y, w)); print("   signals", len(a) + len(b), "hedged %.1f%% sharpe %.2f dd %.0f" % (s["cagr"], s["sh"], s["dd"]), flush=True)
j, k = misc_rs.splits(); u = fresh(pd.DataFrame({"j": j, "k": k + 1}).query("k > 300 and k < @T"), 250); m = np.array([MC[b - 1, a] for a, b in zip(u.j, u.k)]); u = u[(m >= 4e7) & (m < 1e9)]; q = []
for a, b in zip(u.j, u.k):
    if b > LAST[a]: q.append(np.nan); continue
    s = min(b + 126, T); q.append(np.expm1(float(CS[s, a] - CS[min(b + 1, T), a])) - np.expm1(CI[s] - CI[min(b + 1, T)]) if b + 126 <= T else np.nan)
u["z"] = q; v = u.dropna(); print("reverse splits, 126 sessions minus IWM by year:", " ".join(f"{int(y)}:{100*g.z.clip(-1,3).mean():.0f}({len(g)})" for y, g in v.groupby(yr[v.k])))
