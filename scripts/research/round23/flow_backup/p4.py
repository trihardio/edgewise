"""How much each mix of coin books leans on the Flow Book: plan alive, plan with a dead Flow Book still held, for Lean or Backup beside a full, halved or absent Flow Book. December 2026 of the parts that have it."""
from p0 import *
b = pd.read_parquet(D / "b5.parquet").rename(columns=lambda c: c.replace("f15", "chain9_15").replace("f20", "chain9_20")); t = open(D / "b5.txt", encoding="utf-8").read(); import re; q = re.search(r"95% day ([\d.]+) worst prices of 10 October 2025 (\d+) and at 20%: (\d+) gross 95% ([\d.]+)", t); g = {"chain9_15": (float(q[2]) / 100, float(q[1])), "chain9_20": (float(q[3]) / 100, float(q[4]))}
for k, (c_, g_) in g.items(): add(k, b[k], b[k + "|2x"], h=.5, crash=c_, g=g_); print(k, "crash", c_, "gross", g_)
T1, T0 = fin(), fin(("flowc",)); no = [n for n in M.N6 if M.PL[n] != "cr"]; D_ = M.dense(R, M.N6 + list(g)); b1 = b0 = None; rows = []
for f in (1., 2.):
    b1 = b0 = None
    for nm, mn, cap in (("Flow + Lean (today)", M.N6, 1.), ("half Flow + Lean", M.N6, .10), ("Flow + Backup 15", ["chain9_15" if n == "lean_two" else n for n in M.N6], 1.), ("half Flow + Backup 15", ["chain9_15" if n == "lean_two" else n for n in M.N6], .10), ("Flow + Backup 20", ["chain9_20" if n == "lean_two" else n for n in M.N6], 1.), ("half Flow + Backup 20", ["chain9_20" if n == "lean_two" else n for n in M.N6], .10), ("Lean alone", [n for n in M.N6 if n != "flowc"], 1.), ("Backup 15 alone", no + ["chain9_15"], 1.), ("Backup 20 alone", no + ["chain9_20"], 1.), ("no coins", no, 1.)):
        M.TOP["flowc"] = cap; w, m = M.alloc(R, 2027, mn, M.C40, f, 1.); a, z = (M.row(R, R2, D_, T, "x", mn, fc=f) for T in (T1, T0)); b1, b0 = b1 or a, b0 or z
        print(f"{f:.0f}x {nm:24s} Flow at work {w.get('flowc', 0):4.0%} coins' gross {a['gross']} | alive {a['plan']:.1f} bad {a['bad']:.1f} half {a['half']} added {M.added(a, b1):+.1f} | dead {z['plan']:.1f} bad {z['bad']:.1f} added {M.added(z, b0):+.1f} | tested {a['yr']} 2x {a['x2']}", flush=True); rows.append(["mix with backup", f"{nm}|{f}", a["plan"], a["sr"], a["bad"], z["plan"]])
log(rows)
