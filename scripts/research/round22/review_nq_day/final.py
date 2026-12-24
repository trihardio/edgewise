import sys; sys.dont_write_bytecode=True
from rebuild import *
from attack2 import book,line
import warnings; warnings.filterwarnings("ignore")
def st(r):
    y=(r.index[-1]-r.index[0]).days/365.25; e=(1+r).cumprod(); return "%.1f%% a year, Sharpe %.2f, worst fall %.1f"%((e.iloc[-1]**(1/y)-1)*100,r.mean()/r.std()*252**.5,(e/e.cummax()-1).min()*100)
r=pd.read_csv(HERE/"returns_nasdaq_day_book.csv",index_col=0,parse_dates=True).ret; l=pd.read_csv(HERE.parent/"nq_day/returns_nasdaq_day_book.csv",index_col=0,parse_dates=True).ret
for n,x in (("mine",r),("lab",l)): print(n,st(x),"| 2023-26",st(x["2023":]),"| to 11 Dec",st(x[:"2026-12-11"]),"| 2026 to 11 Dec %.1f"%(((1+x["2026":"2026-12-11"]).prod()-1)*100),"| dates",x.index[0].date(),x.index[-1].date(),"doubles",x.index.duplicated().sum(),"corr %.3f"%r.corr(l))
for d in (2,3): line(f"band {5*d} min late",book(panel(delay=d)))
X=panel(); B=book(X)
for y in (2022,2025,2026):
    print(y,"by piece %",(((1+B[B.index.year==y]).prod()-1)*100).round(1).to_dict())
