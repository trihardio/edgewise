"""200 random books: same tier, gate, slots, costs, weekly look and average hold (36 sessions) as the 'six' book."""
from book import *
m=load(); f=feats(m); P=prep(m); g=m["bull"].to_numpy(); U=(m["liq"]|m["mid"]).to_numpy(); L=m["liq"].to_numpy(); rng=np.random.default_rng(17)
out=[]
for n,u,hold in (("1bn",U,36),("liq",L,42)):
    for i in range(100):
        s=np.where(u,rng.random(u.shape),np.nan); e,T=run(P,s,g,"2005-01-01","2020-01-01",N=10,keep=10**5,maxhold=hold); o=odd(e.index)
        out.append((n,stats(e,None,o)["cagr"],stats(e,None,~o)["cagr"],stats(e)["cagr"],stats(e)["sh"],T.pct.mean()))
d=pd.DataFrame(out,columns="u odd even all sh mean".split()); d.to_csv("out/random_books.csv",index=False)
print(d.groupby("u").quantile([.05,.5,.95,1]).round(2).to_string())
