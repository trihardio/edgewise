"""do the pages carry later corrections? month m on its own page against the 'previous month' column of page m+1 and the 'same month last year' column of page m+12"""
import pandas as pd
R=pd.concat([pd.read_parquet(f'data/rev_{b}.parquet') for b in('sii','otc')]).drop_duplicates(['period','code']); V=R.pivot(index='period',columns='code',values='rev'); PM=R.pivot(index='period',columns='code',values='rev_pm'); PY=R.pivot(index='period',columns='code',values='rev_py')
a=(PM.shift(-1)/V-1).stack().dropna(); c=(PY.shift(-12)/V-1).stack().dropna()
f=lambda s:s.groupby(s.index.get_level_values(0).str[:4]).agg(n='size',any=lambda x:(x.abs()>1e-4).mean(),over5=lambda x:(x.abs()>.05).mean())
print(f(a).join(f(c),rsuffix='_12').round(4).to_string())
