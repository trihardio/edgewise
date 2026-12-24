"""Thrown Out: returns files (rolling chain and the fixed 125-session form), against QQQ at the same swings; draws of matched members on the same days"""
from drop_book import *
V = {(H_, dec): book(H_, dec)[0] for H_ in (20, 60, 125, 250) for dec in (0, 1)}; c0 = ix("2016-01-01"); ch = np.zeros(T)
for y in range(2016, 2027):
    a, b = ix(f"{y}-01-01"), ix(f"{y+1}-01-01"); best = max(V, key=lambda v: V[v][e0:a].mean() / (V[v][e0:a].std() + 1e-9)); ch[a:b] = V[best][a:b]
d_ = [str(x)[:10] for x in days[c0:]]; q = np.nan_to_num(qqq[c0:]); bl = np.nan_to_num(bil[c0:]); n = len(q) / 252
def line_(r): e = np.cumprod(1 + r); return f"{100*(e[-1]**(1/n)-1):.1f}% a year, Sharpe {(r-bl).mean()/r.std()*252**.5:.2f}, worst fall {100*(1-e/np.maximum.accumulate(e)).max():.0f}%, swings {100*r.std()*252**.5:.0f}%"
print("\nTHROWN"); yy = yr[c0:]
for tag, x in (("rolling", ch), ("fixed 125, during the year only", V[(125, 0)]), ("average of the four holds, no choice", sum(V[(h, 0)] for h in (20, 60, 125, 250)) / 4)):
    r = q + x[c0:]; k = r.std() / q.std(); same = bl + k * (q - bl); s = pd.Series(r, index=pd.to_datetime(d_)); df = pd.Series(x[c0:]); print(tag, "|", line_(r), "| QQQ same swings", line_(same), f"| difference t {df.mean()/df.std()*len(df)**.5:.1f} | without 2026 {100*(np.prod(1+r[yy<2026])**(252/(yy<2026).sum())-1):.1f}% v QQQ {100*(np.prod(1+q[yy<2026])**(252/(yy<2026).sum())-1):.1f}% | days green {100*(r>0).mean():.0f}% weeks {100*(s.resample('W').apply(lambda z:(1+z).prod()-1)>0).mean():.0f}% months {100*(s.resample('ME').apply(lambda z:(1+z).prod()-1)>0).mean():.0f}% worst day {100*r.min():.1f}% | by year", " ".join(f"{y}:{100*(np.prod(1+r[yy==y])-1):.0f}/{100*(np.prod(1+q[yy==y])-1):.0f}" for y in range(2016, 2027)))
    if tag == "rolling": pd.DataFrame({"date": d_, "ret": r}).to_csv(H / "returns_thrown_out.csv", index=False)
v = pd.read_parquet(D / "events.parquet"); w = v[(v.side == "rem") & v.kind.isin(["swap", "quarter"]) & ~v.deal & (v.eff >= "2012")]; print("reasons", " | ".join(f"{r.eff[2:7]} {r.t}: {r.why[:70]}" for r in w.itertuples()))
