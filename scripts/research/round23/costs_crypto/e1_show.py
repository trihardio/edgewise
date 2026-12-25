import csv,glob,collections
from pathlib import Path
D=collections.OrderedDict()
for f in sorted(glob.glob(str(Path(__file__).parent/"data/e1_*.csv"))):
    for r in csv.DictReader(open(f)): D.setdefault((r['cost'],r['qa'],r['qr']),[]).append([float(r[k]) for k in ('paid','gain1','yard1','gain2','yard2')])
for c in ("meme 1%","meme .15%","meme .3%"):
    X=[(k,[sum(x[i] for x in v)/len(v) for i in range(5)],min(x[1] for x in v),len(v)) for k,v in D.items() if k[0]==c]
    print(c,"paid gain1 yard1 gain2 yard2 | worst, books")
    for k,a,w,n in [x for x in X if x[0][1]==x[0][2]]: print("  ",k[1]," ".join(f"{q:5.2f}" for q in a),f"{w:.1f}",n)
    for k,a,w,n in sorted([x for x in X if x[0][1]!=x[0][2]],key=lambda x:-x[1][1]-x[1][3])[:4]: print("  add/cut",k[1],k[2]," ".join(f"{q:5.2f}" for q in a),f"{w:.1f}")
