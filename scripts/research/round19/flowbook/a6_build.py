from core import *
P=Panel(); G=Sig(P); ck={}
E=['flowM','carryM']
for top in (20,40,80,150,250):
    S=G(E,top,1e6 if top>150 else 2e6); rep(P,f'E top{top} h10',hold(fifths(P,S),10),'a6')
for q in (.1,.3,.5): rep(P,f'E q{q} t40+80',sum(hold(fifths(P,G(E,t),q),10) for t in (40,80))/2,'a6')
for H in (3,5,21,30): rep(P,f'E H{H} t40+80',sum(hold(fifths(P,G(E,t)),H) for t in (40,80))/2,'a6')
for o in (.2,.3,.4,.5):
  for sl in (3,10): rep(P,f'E sticky out{o} ema{sl}',sum(sticky(P,G(E,t),.2,o,slow=sl) for t in (40,80))/2,'a6')
rep(P,'E equal weight',sum(hold(fifths(P,G(E,t),iv=False),10) for t in (40,80))/2,'a6')
for sets in (['flowM'],['flowM','carry3'],['flowM','carryM','flowOI'],['flowM','carryM','retail'],['flowM','carryM','crowd'],['flowM','carryM','crowd','flowOI'],['flowM','crowd']):
    rep(P,'+'.join(sets),sum(hold(fifths(P,G(sets,t)),10) for t in (40,80))/2,'a6')
