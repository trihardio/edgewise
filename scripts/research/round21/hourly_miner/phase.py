"""phase.py ph [year ...]: scores are made every 4 hours (hm.c STEP 4, PH 3 = 00, 04, 08 ... UTC). Is that start hour a lucky one? The same picked formulas and settings, scored at the other hours: PH 0 = 01, 05 ...; 1 = 02, 06 ...; 2 = 03, 07 ... UTC."""
import acct, hm
from acct import *
from pick import load, choose
ph = int(sys.argv[1]); ys = [int(a) for a in sys.argv[2:]] or list(range(2022, 2027)); so = D / f"hm_ph{ph}.so"; src = (ME / "hm.c").read_text().replace("#define PH 3", f"#define PH {ph}"); assert f"#define PH {ph}" in src
(D / f"hm_ph{ph}.c").write_text(src); subprocess.run(["cc", "-O3", "-mcpu=native", "-shared", "-fPIC", "-o", str(so), str(D / f"hm_ph{ph}.c"), "-lm"], check=True); new = ctypes.CDLL(str(so)); hm.LIB = new
m = json.load(open(D / "c2024/meta.json")); print("facts", len(m["names"]), "states", len(m["states"])); V = pd.read_parquet(D / "v_six.parquet"); one = V[[c for c in V if c.endswith(" 1")]]; SETS = [("all", 1), ("all", 2), ("all", 5), ("all", 6), ("wk", 8), ("wk", 9)]; P = {s: load(*s, 0, 0, None) for s in SETS}
for Y in ys:
    h = one[:f"{Y - 1}"]; n = (h.mean() / h.std()).idxmax(); l, hf, bd, e, ev, _ = n.split(); c = Chunk(Y, dec=True); M = 0
    for s in SETS:
        F, G, C = P[s]; w, _s = choose(G, C, pd.Timestamp(f"{Y}-01-01"), float(l)); b = c.books(F, w[None])[0]; M = M + b / (np.abs(b).sum(1).mean() + 1e-12) * 100
    end = c.T if Y < 2026 else int(c.idx.searchsorted(DEC0)); x, t = sim(c, shape(c, M, int(hf)), float(bd), int(e), int(ev), end=end); x.rename("ret").rename_axis("date").to_csv(D / f"ph{ph}_{Y}.csv"); print(ph, Y, round(((1 + x).prod() - 1) * 100, 1), "saved", round(((1 + V[n][str(Y)]).prod() - 1) * 100, 1), "turnover", round(t, 2), flush=True)
log("phase", f"six scored at hour phase {ph}", pd.concat([pd.read_csv(D / f"ph{ph}_{Y}.csv", parse_dates=["date"], index_col="date").ret for Y in ys]))
