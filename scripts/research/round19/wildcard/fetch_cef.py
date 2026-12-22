import pandas as pd, re, yh
a = pd.read_csv(yh.H/"otherlisted.txt", sep="|").iloc[:, [0, 1, 4]]; a.columns = ["s", "n", "e"]
b = pd.read_csv(yh.H/"nasdaqlisted.txt", sep="|")[["Symbol", "Security Name", "ETF"]]; b.columns = ["s", "n", "e"]
x = pd.concat([a, b]).dropna(); x = x[(x.e != "Y") & x.s.str.fullmatch(r"[A-Z]{2,4}")]
x = x[x.n.str.contains(r"fund|trust|income|municipal|closed|opportunit|allocation|high yield|bond|credit|securities|equity|infrastructure|term", case=False)]
x = x[~x.n.str.contains(r"warrant|preferred|acquisition|bancorp|reit\b|\bunits?\b|\brights?\b|notes due|holdings|properties|bank|depositary", case=False)]
print(len(x)); ok = []
for s, n in zip(x.s, x.n):
    v = yh.get(f"X{s}X", "cefnav")
    if v is None: continue
    p = yh.get(s, "cef")
    if p is not None: ok.append((s, n, len(v), v.index[0], p.index[0]))
pd.DataFrame(ok, columns=["s", "n", "nav_n", "nav0", "px0"]).to_csv(yh.H/"cef_list.csv", index=False); print("funds", len(ok))
