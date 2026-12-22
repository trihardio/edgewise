import sys
import pandas as pd
t=pd.read_csv(sys.argv[1]); hs=[int(x) for x in sys.argv[2].split(",")]; n=int(sys.argv[3])
c="feature h ic t_ic ls% t_ls ls_odd ls_even cost% edge/cost by_year".split()
for h in hs:
    s=t[t.h==h].sort_values("edge/cost",ascending=False).head(n)
    print(s[c].round(2).to_csv(index=False,sep=" "))
