"""Save the rebuilt daily returns of both claims, and the last cuts: without 19 May 2021 (exchange trouble that day), per year against 4% cash, and the stock-perp file's own dead names."""
import glob
from c3_sim import *
HERE = OUT.parent; own = pd.read_csv(OUT / "crash_own.csv", parse_dates=["date"]).set_index("date").ret; lab = pd.read_csv(OUT / "crash_lab.csv", parse_dates=["date"]).set_index("date").ret
own.rename("ret").to_csv(HERE / "returns_crash_net_rebuilt.csv")
w = pd.read_pickle(OUT / "wk_c.pkl"); w.index = w.index.tz_localize(None); w.rename_axis("date").rename("ret").to_csv(HERE / "returns_weekend_snapback_rebuilt.csv")
for n, s in (("own", own), ("lab picks", lab)): print(n, "without 19 May 2021:", {a: round(b, 2) for a, b in stats(s.drop(pd.Timestamp("2021-05-19"))).items()}, "| 2025-26:", {a: round(b, 2) for a, b in stats(s["2025":]).items()}, "| zero days", round((s == 0).mean(), 2))
M = np.load(OUT / "V_ev_0.001_0.npy"); m = pd.Series(M.mean(0), idx); print("average of all 384, 2025-26:", {a: round(b, 2) for a, b in stats(m["2025":]).items()}, "2022-26", {a: round(b, 2) for a, b in stats(m["2022":]).items()})
f = {}
for p in glob.glob(str(HERE.parents[1] / "round19/frontier/data/tradfi/*.parquet")): x = pd.read_parquet(p, columns=["qv"]); f[Path(p).stem] = (x.index[0], x.index[-1])
f = pd.DataFrame(f, index=["first", "last"]).T; print("stock perps", len(f), "end before 20 Dec 2026:", list(f.index[pd.to_datetime(f["last"]) < pd.Timestamp("2026-12-20", tz="UTC")]), "listed by 1 July 2026:", int((pd.to_datetime(f["first"]) < pd.Timestamp("2026-07-01", tz="UTC")).sum()))
