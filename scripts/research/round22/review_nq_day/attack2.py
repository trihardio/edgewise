from rebuild import *
import warnings; warnings.filterwarnings("ignore")
def book(X,ys=range(2020,2027)):
    P=[c for c in X if "band_all" not in c and "bh" not in c]; W=weights(X[P],ys); Y=X[X.index.year>=ys[0]][P]; w=W.loc[Y.index.year].set_index(Y.index); return Y*w
def line(t,b):
    r=b.sum(axis=1); s=stats(r); q=stats(r[r.index.year>=2023]); print(t.ljust(30),s["cagr"],s["sharpe"],s["dd"],"| 23-26",q["cagr"],q["sharpe"],q["dd"],flush=True)
if __name__=="__main__":
    T=[("base",{}),("cost x2",dict(cost=2)),("cost x3",dict(cost=3)),("band 5 min late",dict(delay=1)),("night fill 16:01",dict(late_night=True)),("VWAP exit every bar",dict(vwap_every_bar=True)),
     ("no filter z",dict(z1=-99,z2=-99)),("z -0.5/-1",dict(z1=-.5,z2=-1.)),("z -1.5/-2",dict(z1=-1.5,z2=-2.)),("noise 7 days",dict(look=7)),("noise 10",dict(look=10)),("noise 20",dict(look=20)),("noise 40",dict(look=40)),
     ("orb body 0",dict(bodymin=0.)),("orb body .5",dict(bodymin=.5)),("night 15 only",dict(shares=("c1545",))),("night 30 only",dict(shares=("c1530",))),("night 60 only",dict(shares=("c15",))),("night 120 only",dict(shares=("c14",)))]
    for t,k in T: line(t,book(panel(**k)))
