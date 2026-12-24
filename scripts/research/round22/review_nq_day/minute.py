"""Every order that waits for a closed bar goes out one minute later; timed exits and resting stops stay. Saves the corrected returns."""
from rebuild import *
from attack2 import line
import warnings; warnings.filterwarnings("ignore")
X=panel(); c=[k for k in X if "band_all" not in k]; W=weights(X[c],range(2020,2027))
def go(t,**k):
    Z=panel(**k); Y=Z[Z.index.year>=2020][c]; B=Y*W.loc[Y.index.year].set_index(Y.index); line(t,B); return B.sum(axis=1),Z
a,_=go("on time"); b,Z=go("one minute late",minute=True,late_night=True); go("one minute late, 2x cost",minute=True,late_night=True,cost=2)
print({k:(round(X[k].mean()*1e4,2),round(Z[k].mean()*1e4,2)) for k in c}); print(stats(b)["years"])
b.rename("ret").rename_axis("date").to_csv(HERE/"returns_nasdaq_day_book_1min_late.csv")
