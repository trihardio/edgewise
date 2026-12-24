"""Would a filter against dying companies help? The upper limit: every one of the nine books on the repaired table, never holding a company that later left the exchange or froze for 90 days (perfect foresight), 2021 to 2026. foresight.py <book>"""
import sys, pathlib; b = sys.argv[1]; D0 = pathlib.Path("scripts/research/round22/idx_dead/data").resolve(); sys.dont_write_bytecode = True; V = D0 / "mirror/new/scripts/research/round21/vetoes"; sys.path.insert(0, str(V))
import numpy as np, pandas as pd, idx_books as B
s = open(V / "idx_books.py", encoding="utf-8").read()
if b.startswith("neural"): s = s.replace('for t in "abcde"', 'for t in "pqrsu"')
exec(compile(s.split('if __name__ == "__main__"')[0], str(V / "idx_books.py"), "exec"), B.__dict__)
o = pd.read_parquet(D0 / "names.parquet"); end = o["last"].max(); gone = set(o.index[(o["last"] < end) | (o["lt"] < end - pd.Timedelta(days=90))]); days, names, f = B.BOOKS[b](); g = np.isin([str(n)[-4:] for n in names], list(gone)); M = np.tile(g, (len(days), 1)); r0, r1 = f(), f(M, True); a, z = B.st(r0), B.st(r1)
rng = np.random.default_rng(5); al = np.flatnonzero(~g); q = [B.st(f(np.tile(np.isin(np.arange(len(names)), rng.choice(len(names), g.sum(), False)), (len(days), 1)), True))["cagr"] for _ in range(10)]
print(f"{b:10} base {a['cagr']:.1f} sharpe {a['sh']:.2f} | without the {g.sum()} later dead {z['cagr']:.1f} {z['sh']:.2f} | without {g.sum()} random names, ten draws: mean {np.mean(q):.1f}, from {min(q):.1f} to {max(q):.1f}", flush=True)
pd.DataFrame({"base": r0, "foresight": r1}).to_parquet(D0 / f"out/F_{b}.parquet")
