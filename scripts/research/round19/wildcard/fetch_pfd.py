import pandas as pd, re, yh
a = pd.read_csv(yh.H/"otherlisted.txt", sep="|"); a = a[a["ETF"] != "Y"]; s = a["ACT Symbol"].astype(str); m = s.str.contains(r"\$[A-Z]$|\$$") & ~a["Security Name"].astype(str).str.contains("warrant|right", case=False); L = [x.replace("$", "-P") for x in s[m]]
b = pd.read_csv(yh.H/"nasdaqlisted.txt", sep="|"); n = b["Security Name"].astype(str); L += list(b.Symbol[n.str.contains("preferred|notes due|depositary shares.*%", case=False) & (b.ETF != "Y")].astype(str)); print(len(L)); k = 0
for x in L: k += yh.get(x, "pfd") is not None
print("got", k)
