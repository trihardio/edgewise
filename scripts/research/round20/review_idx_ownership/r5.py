from core import *
B = pd.concat([pd.read_parquet(D / "g288_yahoo.parquet")[:"2020-12-31"], pd.read_parquet(D / "g288_exch.parquet")["2021-01-01":]]).astype(float); B = B.fillna(0.)
def chain(B, a=2014, show=True):
    ch, pk = [], {}
    for y in range(a, 2027):
        h = B["2011-01-01":f"{y-1}-12-31"]; k = (h.mean() / h.std()).idxmax(); pk[y] = k; ch.append(B.loc[str(y), k])
    return pd.concat(ch), pk
f = lambda r, a, z="2026-12-23": {k: (float(v) if k != "yrs" else [float(x) for x in v.values()]) for k, v in stats(r, a, z).items()}
c, pk = chain(B); print("all 288", pk); print(f(c, "2014-01-01", "2020-12-31")); print(f(c, "2021-01-01")); c.rename("ret").to_csv(D.parent / "corrected_chain_288.csv")
for h in (5, 10, 15, 20):
    s = B[[k for k in B if k.split("|")[2] == str(h)]]; c, pk = chain(s); print("hold", h, "picks 21-26", [pk[y] for y in range(2021, 2027)], f(c, "2021-01-01"), f(c, "2014-01-01", "2020-12-31")["cagr"])
s = B[[k for k in B if k.startswith("fib") and k.endswith("|10")]]
for era in (("2011-01-01", "2020-12-31"), ("2021-01-01", "2026-12-23")):
    print(era); print(pd.DataFrame({h: {o: f(s[f"fib+mom|{o}|{h}|10"], *era)["sh"] for o in range(0, 60, 5)} for h in (5, 10, 15, 20)}).T.to_string())
