"""Whole book with money of its own in the account simulator, the band on chips and gold, sameness, and the saved returns."""
import sys; sys.dont_write_bytecode=True
from rebuild import *
import yfinance as yf
def other(s):
    out=[]
    for y in range(2020,2027):
        d=pd.read_parquet(H.parent/f"nq_shares/data/{s}_5m_{y}.parquet",columns=["time","open","high","low","close","volume"]); t=pd.to_datetime(d["time"],utc=True).dt.tz_convert("America/New_York"); m=(t.dt.hour*60+t.dt.minute).to_numpy(); ok=(m>=570)&(m<960); d=d[ok].assign(day=t[ok].dt.tz_localize(None).dt.normalize(),k=(m[ok]-570)//5); d["pv"]=(d.high+d.low+d.close)/3*d.volume; out.append(d)
    d=pd.concat(out); A={c:d.pivot(index="day",columns="k",values=c).reindex(columns=range(78)) for c in ("open","close","volume","pv")}; days=A["open"].index; c=A["close"].ffill(axis=1).to_numpy(); o=A["open"].bfill(axis=1).to_numpy(); o=np.where(np.isnan(o),c,o)
    a=yf.Ticker(s).history(start="2020-01-01",auto_adjust=False); a.index=a.index.tz_localize(None).normalize(); last=c[:,-1]; div=a["Dividends"].reindex(days).fillna(0).to_numpy(); sp=a["Stock Splits"].reindex(days).fillna(0).to_numpy(); later=np.array([np.prod(sp[i+1:][sp[i+1:]>0]) for i in range(len(sp))]); div=div*later
    prev=np.r_[np.nan,last[:-1]]; div=np.where(sp>0,div+prev*(1-1/np.where(sp>0,sp,1)),div)
    vw=np.nancumsum(A["pv"].to_numpy(),1)/np.maximum(np.nancumsum(A["volume"].to_numpy(),1),1); half=np.array([x.strftime("%Y-%m-%d") in HALF for x in days]); return dict(d=days,c=c,o=o,vw=vw,div=div,off=last,op=o[:,0],half=half),sp
for s in ("SMH","GLD"):
    S,sp=other(s); b,f,v,*_=pieces(S); r=pd.Series(daypnl(b,S,.01),S["d"])[v]; print(s,"days",len(S["d"]),"splits",sp[sp>0],"band with filter, 1 cent:",stat(r),"20-22",stat(r[r.index.year<2023])["sh"],"23-26",stat(r[r.index.year>2022])["sh"],"| 2 cents",stat(pd.Series(daypnl(b,S,.02),S["d"])[v])["sh"],"|",years(r))
A,B=run(25000,Q=GQ,S=GS).ret,run(13500,Q=GQ,S=GS).ret; B2=run(13500,mult=2,Q=GQ,S=GS).ret; D1=run(13500,night=False,Q=GQ,S=GS).ret
for r,n in ((A,"returns_nasdaq_day_shares_rebuilt.csv"),(D1,"returns_day_half_on_top_rebuilt.csv"),(B,"data/both.csv"),(B2,"data/both_x2.csv")): r=r.copy(); r.index.name="date"; r.rename("ret").round(8).to_csv(H/n)
o=pd.read_csv(H.parents[1]/"round22/review_nq_day/returns_nasdaq_day_book.csv",index_col=0,parse_dates=True).ret
for n,r in (("whole",A),("day",D1)): j=pd.concat([r,o],axis=1,keys=["a","b"],sort=True).dropna(); print(n,"corr with the live contract book daily",round(j.corr().iloc[0,1],2),"weekly",round(j.resample("W").sum().corr().iloc[0,1],2),"green days/weeks/months",round((r[r!=0]>0).mean()*100),round((r.resample("W").sum()>0).mean()*100),round((r.resample("ME").sum()>0).mean()*100),"without 2020",stat(r[r.index.year!=2020]))
sys.path.insert(0,str(H.parent/"nq_shares")); HH=H
import port as PT; M=PT.M; R,R2,T,D=M.data(); R,R2,T,D=PT.add(R,R2,T,D,"whole",HH/"data/both.csv",HH/"data/both_x2.csv",False); t,_=PT.compare([("whole, own money",["whole"],{})],R,R2,T,D,(1.,)); print("plan",round(100*T.loc["whole","plan"],1)); print(t[["account","book","yr","sr","dd","plan","fall","bad","added","gain","t"]].to_string(index=False))
