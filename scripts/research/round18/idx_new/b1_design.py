"""N3 book, design 2021-02 to 2024-12: ten versions fixed before the run (five scores, two tiers, 15 names, keep to rank 30). Odd / even quarters apart."""
from book import *
m = load(); f = facts(m)
SC = {"SUE": ["sue"], "EP": ["ep"], "SUE+EP": ["sue", "ep"], "SUE+EP+ROE": ["sue", "ep", "roe"], "SUE+EP+HI": ["sue", "ep", "dist52"]}
rows, cur = [], {}
def line(nm, e, t, e2=None):
    r = e.pct_change().dropna(); o = odd(r.index); an = lambda x: 245 * 100 * x.mean(); sh = lambda x: x.mean() / x.std() * 245 ** .5
    b = m["bull"].reindex(r.index); y = (1 + r).groupby(r.index.year).prod().sub(1).mul(100)
    d = dict(ver=nm) | stats(e, t) | dict(sh_odd=sh(r[o]), sh_even=sh(r[~o]), ann_bull=an(r[b]), ann_not=an(r[~b]), ann_bear=an(r[m["bear"].reindex(r.index)])) | {str(k): v for k, v in y.items()}
    if e2 is not None: d |= dict(cagr2=stats(e2)["cagr"], sh2=stats(e2)["sharpe"])
    return d
st = None
for tier in ("liq", "all"):
    for n, k in SC.items():
        s = score(m, f, k, tier); e, t = run(m, s); e2, _ = run(m, s, mult=2.0); st = st or e.index[0]
        rows.append(line(f"{n}|{tier}", e, t, e2)); cur[f"{n}|{tier}"] = e
    e = tier_curve(m, tier, st); rows.append(line(f"TIER|{tier}", e, None))
X = m["X"][m["X"].index >= st]; rows.append(line("IHSG", X / X.iloc[0], None))
T = pd.DataFrame(rows).round(2); T.to_csv("out/b1_design.csv", index=False); pd.DataFrame(cur).to_parquet("cache/b1_curves.parquet")
print("from", st.date()); print(T[["ver", "cagr", "sharpe", "dd", "cagr2", "sh2", "sh_odd", "sh_even", "ann_bull", "ann_not", "ann_bear"]].to_string(index=False))
print(T[["ver", "2021", "2022", "2023", "2024", "n_yr", "mean_tr", "med_tr", "win", "turn"]].to_string(index=False))
