"""Paper has weights for six net groups only (scores netm and netsm). Does the book need the third score, neta, which uses eight more?"""
from simple import *
A = votesS("L", 40)
for M in (10, 20, 40):
    B, V = vN(M); W = joined(A, B); r = q(W, smax=.1); full(f"no neta, best {M} neural voters", r, M == 20); full("   Rp 1 bn", q(W, smax=.1, cap=1e9), False)
    if M == 20: print("2x costs", st(q(W, smax=.1, k=2.))); print("2027 neural voters", V[2027]); print("2027 leaders voters", voters("L", 40)[2027])
