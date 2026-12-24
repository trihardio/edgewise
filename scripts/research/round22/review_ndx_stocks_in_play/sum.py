"""Figures of the two corrected files."""
import pandas as pd
from pathlib import Path
from day import stat
H=Path(__file__).resolve().parent
for a,b in (('data/day2_own_mean_draw.csv','returns_opening_auction_pairs_corrected.csv'),('data/night_own_1549.csv','returns_overnight_auction_pairs_corrected.csv')):
    z=pd.read_csv(H/a,index_col=0,parse_dates=True).ret; z.to_csv(H/b); by=z.groupby(z.index.year).sum().idxmax(); print(stat(z,'FILE '+b[8:30])); print(stat(z[z.index.year!=by],f'FILE   without {by}')); g=lambda f:round((((1+z).groupby(z.index.to_period(f)).prod()-1)>0).mean()*100)
    print('FILE green day week month',round((z>0).mean()*100),g('W'),g('M'),'worst day',round(z.min()*100,1),'days',len(z),str(z.index[0])[:10],str(z.index[-1])[:10],'since 2022',round((z[z.index>='2022'].mean()/z[z.index>='2022'].std())*252**.5,2),'last 63 days %',round(((1+z.tail(63)).prod()-1)*100,1))
