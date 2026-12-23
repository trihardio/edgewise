def ds(s): e=(1+s).cumprod(); y=(s.index[-1]-s.index[0]).days/365.25; return f"cagr {(e.iloc[-1]**(1/y)-1)*100:.1f} sharpe {s.mean()/s.std()*(len(s)/y)**.5:.2f} fall {(1-e/e.cummax().clip(lower=1)).max()*100:.1f}"
dy=lambda s:' '.join(f'{y}:{((1+g).prod()-1)*100:.0f}' for y,g in s.groupby(s.index.year))
