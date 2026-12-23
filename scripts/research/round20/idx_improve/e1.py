"""Stage 1: the books alone, and how to put them in one account."""
from ex import *
L, Nn, N3, Tr = leaders(), neural(), neural("netsm", 3, 4., -1.), trend("mom"); S = "1 combine"
w = lambda s, x, **k: {**s, "wt": x, **k}
print("columns: Rp 100m then Rp 1bn; cagr sharpe dd mar | median of 10 with 10% of signals missed")
line("L alone", [L], S); line("N alone", [Nn], S); line("N3 alone", [N3], S); line("T alone", [Tr], S)
line("L+N half each", [w(L, .5), w(Nn, .5)], S)
line("L+N+T third each", [w(L, 1/3), w(Nn, 1/3), w(Tr, 1/3)], S)
line("L+N+T shared cash .5 each", [w(L, .5), w(Nn, .5), w(Tr, .5)], S)
line("L+N shared cash 1 each", [L, Nn], S)
line("L+N shared cash .75 each", [w(L, .75), w(Nn, .75)], S)
line("L+N+N3 .4 .4 .2", [w(L, .4), w(Nn, .4), w(N3, .2)], S)
line("L+N+N3+T quarter", [w(x, .25) for x in (L, Nn, N3, Tr)], S)
line("L+N+N3+T .4 each shared", [w(x, .4) for x in (L, Nn, N3, Tr)], S)
line("L+N half, a stock once", [w(L, .5), w(Nn, .5)], S, uniq=1)
line("L+N .75 a stock once", [w(L, .75), w(Nn, .75)], S, uniq=1)
line("L+N half, stock cap 7%", [w(L, .5), w(Nn, .5)], S, smax=.07)
line("L+N half 15 names each", [w(L, .5, K=15), w(neural("netsm", 15), .5)], S)
line("L+N half 7 names each", [w(L, .5, K=7), w(neural("netsm", 7), .5)], S)
