"""Single books with the yearly choice, in my simulator: the bar to beat. Then the first combinations on those same rolled sleeves."""
from roll import *; from ex import *
S = "10 rolled"; L, L8 = rolled("L"), rolled("L", "7-10"); Na, N8, N3 = rolled("N"), rolled("N", "7+"), rolled("N", "3"); Tr = rolled("T")
for n, s in (("L", L), ("L 7-10", L8), ("N", Na), ("N 7+", N8), ("N3", N3), ("T", Tr)): print(n, {str(y)[2:]: v for y, v in s["picks"].items() if y > 2010})
for n, s in (("L any K", L), ("L 7-10 names", L8), ("N any K", Na), ("N 7+ names", N8), ("N 3 names", N3), ("T", Tr)): line(n, [s], S); line(n + ", 2x costs", [s], S, k=2.); show("   by year", run([s])["2011":])
kw = dict(rate=RP)
line("L8+N8 half", [w(L8, .5), w(N8, .5)], S); line("  + bills", [w(L8, .5), w(N8, .5)], S, **kw); line("  + bills, sized by breadth", [w(L8, .5, mult=SIZE), w(N8, .5, mult=SIZE)], S, **kw)
line("L8+N8+T third + bills", [w(L8, 1/3), w(N8, 1/3), w(Tr, 1/3)], S, **kw); line("L8+N8+T sized", [w(s, 1/3, mult=sized(s)) for s in (L8, N8, Tr)], S, **kw)
line("L8+N8 .4 +N3 .2 + bills", [w(L8, .4), w(N8, .4), w(N3, .2)], S, **kw); line("L8+N8+N3+T .25 + bills", [w(s, .25) for s in (L8, N8, N3, Tr)], S, **kw)
