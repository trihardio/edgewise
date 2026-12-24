"""Does the write-down switch work in the simulators where no holding ever stopped for 60 sessions? With the limit cut to 5 sessions it must fire, and lower the result. selfcheck.py neural10|events|opener"""
import sys, pathlib; b = sys.argv[1]; D0 = pathlib.Path("scripts/research/round22/idx_dead/data").resolve(); sys.dont_write_bytecode = True; V = D0 / "mirror/new/scripts/research/round21/vetoes"; sys.path.insert(0, str(V))
import numpy as np, idx_books as B
s = open(V / "idx_books.py", encoding="utf-8").read().replace('for t in "abcde"', 'for t in "pqrsu"').replace("return s.sim(x, g, start=START, cost=cost, **kw)", "return s.sim(x, g, start=START, cost=cost, dead=s.WD or 0, **kw)"); exec(compile(s.split('if __name__ == "__main__"')[0], str(V / "idx_books.py"), "exec"), B.__dict__)
_, _, f = B.BOOKS[b](); S = sys.modules[{"neural10": "sim", "events": "idx", "opener": "core"}[b]]; a = B.st(f())["cagr"]; src = pathlib.Path(S.__file__).read_text(encoding="utf-8")
if b == "neural10": S.last = (lambda g: lambda t, s: g(t, s) - 55)(S.last); S.WD = 1.
else:
    n = {"events": ("i-p['lt']>=60", "i-p['lt']>=5"), "opener": ("idle >= 60", "idle >= 5")}[b]; assert src.count(n[0]) == 1; k = "def book(" if b == "events" else "def run("; exec(compile("WD = 1.\n" + src[src.index(k):].replace(*n).split("\ndef " if b == "events" else "\ndef stats")[0], "x", "exec"), S.__dict__)
S.DEAD.clear(); z = B.st(f())["cagr"]; print(b, "normal", round(a, 1), "| limit 5 sessions, all lost:", round(z, 1), "fired", len(S.DEAD), [str(x[0]) for x in S.DEAD][:6]); assert not S.DEAD or z < a
