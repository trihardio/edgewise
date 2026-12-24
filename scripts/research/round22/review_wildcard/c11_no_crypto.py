"""Reviewer's question, chosen after seeing 14 November: claim 1 without crypto-linked shares, marked every hour."""
import c9_daily as Z
from c9_daily import *
names = [s+"USDT" for s in "MSTR MSTU BMNR COIN CRCL HOOD SBET MARA RIOT STRC CONL BITF CLSK IREN GLXY ZCSH FWDI CYPH BITO BNC".split()]; print("left out", [s for s in names if s in A.syms])
T = A.entries(delay=1, names=~np.isin(np.array(A.syms), names)); T = T[T.s0.isin(ALL)]; W = A.weekly(T, A.CAND).reindex(ALL).fillna(0.); r, pk = A.roll_top3(W); Z.T, Z.r = T, r
book(steps1(lambda s: pk[s]), "claim 1 without crypto-linked shares, rolling exits", "data/c11_new.csv"); book(steps1(lambda s: [47, 57, 62]), "   paper exits", "data/c11_paper.csv")
