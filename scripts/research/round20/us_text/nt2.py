from book import *
print({int(y): round(100*(np.prod(1+B['IWM'][yr==y])-1),1) for y in range(2011,2027)})
e = pd.read_parquet(W / "e_nt.parquet"); e = e[(e.p >= 3) & ~(e.dv20 < 1e6) & (e.mc>=3e8)]
o = run(wants(e.j.values, e.k.values, 63)); s=pd.Series(o['ret'],index=days[o['t']]); x=s[s.index>=np.datetime64('2026-01-01')]
print(x.sort_values().tail(6)); print(x.sort_values().head(4)); m=x.copy(); m.index=pd.DatetimeIndex(m.index); print(m.resample('ME').sum().round(3).to_dict().values()); print(o['n'][-245::20], o['gross'][-245::20].round(2))
q=e[e.y==2026][['j','k','p','mc','m126','g63','x63','s63','day0']].assign(s=YS[e[e.y==2026].j], src=SRC[e[e.y==2026].j]); print(q.sort_values('s63').head(14).round(2).to_string()); print(q.s63.describe())
