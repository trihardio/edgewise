"""Majors only: BTC plain, ETH and SOL staked, short where funding is best."""
import eng as E, itertools
tb=E.tbill(); V=("bn","by","hl"); S={"s7":E.simple(V,7),"s14":E.simple(V,14),"s30":E.simple(V,30)}
for lab,cb,cs in (("staked",[(l,v) for l in ("st","spot") for v in V],{"BTC","ETH","SOL"}),("plain",[("spot",v) for v in V],{"BTC","ETH","SOL"}),("staked+",[(l,v) for l in ("st","spot","bs") for v in V],{"BTC","ETH","SOL","XRP","BNB","DOGE","HYPE"})):
    A=E.pairs(cb,coins=cs)
    if lab.startswith("staked"):                                              # plain ETH or SOL only where no staked market exists yet
        st={c:E.P("st","o")[c].notna().rolling(30).sum().shift(1).to_numpy()>=30 for c in ("ETH","SOL")}
        for j,(c,L) in enumerate(zip(A["coin"],A["L"])):
            if L=="spot" and c in st: A["ok"][:,j]&=~st[c]
    n=len(cs)
    for s in S:
        for h,l in ((30,.5),(60,0),(60,.5)): E.show(lab+" "+s,A,E.lay(A,S[s]),tb,slots=n,hold=h,leave=l,majcap=1.0)
