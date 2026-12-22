import pandas as pd
t=pd.read_csv("out/grid1.csv")
for c in "wfdxh": print(t.groupby(c)[["R","cagr","sr","dd"]].median().round(2).to_string())
for h in ("no","btc","alt"): print(t[t.h==h].sort_values("sr",ascending=False).head(6)[["w","f","d","x","h","n","R","cagr","sr","dd","yrs"]].to_string(index=False))
print(t[(t.w=="8-25")&(t.f=="down")&(t.d=="hh5")&(t.x=="v0")].to_string(index=False))
