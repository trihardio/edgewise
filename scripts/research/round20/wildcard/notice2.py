from notice1 import *
e = pd.read_parquet(D / "notice_pan.parquet"); t = T.set_index("code").title; e["title"] = e.code.map(t)
for k in ("convert", "airdrop", "completes", "learn"):
    g = e[e.tag == k]; print("==", k); [line(q, f" {y}") for y, q in g.groupby("y") if len(q) > 5]; line(g[g.p24 > .05], " after +5% day"); line(g[g.p24 <= .05], " calm")
    print(g.sample(min(7, len(g)), random_state=1)[["title", "p24", "r24", "r168", "f168"]].round(3).to_string(index=False, header=False, max_colwidth=95))
