"""Average of the 243 Lean versions for each set of exchanges, on all members or only on coins OKX trades that day. Saves the weights by signal day. c2_sets.py BG:all G:okx ..."""
import re, time
from sim import *
sys.path.insert(0, str(RR / "round21/more_venues")); from p3lib import *
r, f, can = rl.returns(); days = rl.days; s0 = int(np.searchsorted(days, pd.Timestamp("2023-11-01")))
Z = {k: rl.Z[k] for k in rl.Z.files if k[:2] in ("B_", "G_")} | {f"O_{k}": v for k, v in okx(rl.C, days).items()}; rl.Z = Z; F = {e: rl.facts(e, rl.M) for e in "BGO"}; sh = [re.sub(r"^1(?:000)+", "", c[:-4]) for c in rl.C]
L = np.zeros(rl.M.shape, bool); LATE = (days > pd.Timestamp("2026-11-25"))[:, None]
for j, c in enumerate(sh):
    p = RR / f"round20/carry/data/okx_fund/{c}.parquet"
    if p.exists(): t = pd.to_datetime(pd.read_parquet(p, columns=["funding_time"]).funding_time, unit="ms"); L[:, j] = (days >= t.min().ceil("D")) & (days < t.max().floor("D"))
L = (L & ~LATE) | np.isfinite(Z["O_ttp"])
np.save(ME / "data/okx_listed.npy", L)
for a in sys.argv[1:]:
    s, m = a.split(":"); m_ = rl.M & L if m == "okx" else rl.M; t0 = time.time(); sig = {k: rl.rk(np.where(m_, sum(F[e][k] for e in s), np.nan)) for k in F["B"]}; av = np.zeros(r.shape, "float32"); by = {q: np.zeros(r.shape, "float32") for q in ("lean", "size", "both")}
    def each(i, w): av.__iadd__(w / len(VERS)); by[VERS[i][0][0]].__iadd__(w * 3 / len(VERS))
    books(sig, r, f, can, s0, each=each); np.savez(ME / f"data/w_{s}_{m}.npz", W=av, **by); x = pd.Series(rl.pnl(av, r, f, .0015)[0], days + pd.Timedelta(days=1))["2024-04":"2026-12-21"]; line(a, x); print(round(time.time() - t0), "s", flush=True)
