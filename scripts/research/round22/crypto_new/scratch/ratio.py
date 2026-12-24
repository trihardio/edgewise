import sys; sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[1]))
from n1 import *
g=load("gate-io-futures"); e=[(r.m,r.coin,r.oi,ST[r.coin].get(r.m-pd.Timedelta(days=1),np.nan),r.mark) for r in g[(g.m>="2023-11-01")&g.coin.isin(ST)].itertuples()]; e=pd.DataFrame(e,columns="m coin rec arch mark".split()).dropna(); e=e[(e.rec>100)&(e.arch>100)]; e["r"]=np.log2(e.arch/e.rec)
t=e.groupby(e.m.dt.to_period("Q")).r.describe(percentiles=[.05,.25,.5,.75,.95]).round(2); print(t.to_string())
# rank correlation across coins inside each month
q=e.assign(a=np.log(e.arch*e.mark),b=np.log(e.rec*e.mark)).groupby("m")[["a","b"]].apply(lambda x:x.rank().corr().iloc[0,1]); print("rank corr of open interest by month, min/median", q.min().round(3), q.median().round(3)); print(e[e.m=="2024-06-01"].sort_values("rec",ascending=False).head(6).to_string())
# change of the archive's meaning inside a coin: log ratio of one-day OI steps on the switch date
