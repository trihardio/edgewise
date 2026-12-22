from engine import *
f=features(); a=pd.read_parquet(C/"book1x.parquet"); w=pd.read_parquet(C/"w.parquet")
def line(nm,x):
    i,o=stats(x,IS),stats(x,OOS); print(f"{nm:34s} IS {i['sharpe']:5.2f} {i['ret']:+7.1%} | OOS {o['sharpe']:5.2f} {o['ret']:+7.1%} dd {o['mdd']:.1%}")
line("base",a.net)
line("drift-aware cost",book(f,drift=True).net)
for d in (1,4,12): line(f"trade {d}h later",book(f,delay=d).net)
line("long leg only (x1 half cap)",book(f,side="long").net); line("short leg only",book(f,side="short").net)
line("taker only",book(f,score=lambda a,b:a).net); line("funding only",book(f,score=lambda a,b:-b).net)
line("price only (no funding pnl)",a.price+a.cost); line("price gross",a.price)
for t in (20,40,80,120,200): line(f"top {t}",book(f,tops=(t,)).net)
for h in (1,3,7,14,28): line(f"hold {h}",book(f,holds=(h,)).net)
for tk,fd in ((1,1),(3,3),(7,1),(7,7),(14,3),(14,14),(30,3),(30,30)):
    line(f"taker {tk}d funding {fd}d",book(features(tk,fd)).net)
for q in (0.1,0.3): line(f"frac {q}",book(f,frac=q).net)
