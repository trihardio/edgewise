"""Fresh market and fresh years: Binance spot, July 2017 to June 2020, all pairs in USDT (or BTC), dead ones included. Same net, spot fees 0.10% a side."""
from fnet import *
from fresh_byb import own
import fnet, sys, warnings; warnings.filterwarnings("ignore"); fnet.MEME = np.zeros(9999, bool)
q = sys.argv[1]; ix2 = pd.date_range("2017-07-01", "2020-07-01", freq="15min", inclusive="left", tz="UTC").as_unit("us"); tn = len(ix2); d2 = ix2[::96]; y2 = np.asarray(d2.year); fs = sorted(p for p in (D/"spot15").glob(f"*{q}.parquet") if p.stem not in ("TUSDUSDT", "USDCUSDT", "PAXUSDT", "BUSDUSDT", "USDSUSDT", "USDSBUSDT", "EURUSDT", "GBPUSDT", "AUDUSDT", "PAXGUSDT"))
def ld(s): x = pd.read_parquet(D/"spot15"/f"{s}.parquet"); x.index = x.index.as_unit("us"); return x
B, U_, V = own(ld, [p.stem for p in fs], 5e5 if q == "USDT" else 50, 30, 100, ix2, tn, None); print(len(fs), q, "pairs; tradable a day by year", {int(y): round(U_[:, y2 == y].sum(0).mean(), 1) for y in range(2017, 2021)})
ps = [(m, 1, 0, H, None) for m in (5, 7, 10, 14) for H in (16, 48)]; x = run(ps, top=40, uni_=U_, bars_=lambda i: B[i], cost=.002, maker=.001, ids=range(len(fs)), tv_=V, tn=tn, fund=False)
def pr(lab, d, r): c, s, dd = st(d[60:]); print(f"{lab:22s} {c:5.1f}% SR {s:4.2f} dd {dd:4.1f} n {len(r)}/{r.t.floordiv(96).nunique()}d {r.r.mean()*1e4:.0f}bp win {(r.r > 0).mean()*100:.0f}% |", " ".join(f"{y}:{(np.prod(1+d[y2 == y])-1)*100:+.1f}" for y in range(2017, 2021))); log([(f"fresh_spot_{q}", lab, "", round(c, 2), round(s, 2), round(dd, 1), len(r), "")])
for p in ps: pr(f"depth {p[0]} hold {p[3]//4}h", x[p][0], x[p][2])
for H in (16, 48): z = [x[(m, 1, 0, H, None)] for m in (5, 7, 10, 14)]; pr(f"ladder hold {H//4}h", sum(a[0] for a in z)/4, pd.concat([a[2] for a in z]))
