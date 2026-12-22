from rv import *
LB = R + "scripts/research/round19/flowbook/"
lab = {k: pd.read_csv(LB + f"returns_{k}.csv", index_col=0, parse_dates=True).ret.loc["2022":] for k in ("flow_grid10", "flow_machine", "flow_v2")}
mine = {"flow_grid10": "roll_pick", "flow_machine": "mach_pick", "flow_v2": "fixed_both"}
for k, r in lab.items():
    r.index = r.index.tz_localize("UTC") if r.index.tz is None else r.index
    m = pd.read_parquet(f"data/{mine[k]}.parquet").ret.loc["2022":]; print(k, stats(r)["years"], stats(r)["cagr"], stats(r)["sharpe"], "corr with mine", round(r.corr(m), 3), {y: round(r[str(y)].corr(m[str(y)]), 3) for y in range(2022, 2027)})
fix = lambda n: pd.read_parquet(LB + f"data/{n}.parquet").rename(columns=lambda c: c.split(":")[1]).reindex(index=idx, columns=cols).fillna(0).astype(float)
T = pd.read_parquet("data/trend.parquet"); G10, V2, BL, TR = fix("T_grid10"), fix("T_v2"), fix("T_blind_t2"), fix("T_trend")
print("trend weights: max gap", float((T - TR).abs().max().max()), "| my avg grid vs lab: mean abs gap / gross", round(float((pd.DataFrame(np.load(S + "avg.npy"), idx, cols) - V2).abs().sum(axis=1)["2022":].mean()), 3))
def layer(X, l):
    X = X + T if "t" in l else X
    return voltarget(X)[0] if "v" in l else X
lp = {2022: "t", 2023: "t", 2024: "tv", 2025: "tv", 2026: "t"}
def join(X):
    out = pd.DataFrame(0., idx, cols)
    for l in ("t", "tv"):
        Z = layer(X, l); y = pd.Series(idx.year, idx).shift(-1).ffill()
        m = y.map(lp).eq(l).to_numpy(); out[m] = Z[m]
    return out
for nm, X in (("lab grid10 weights, my simulator, lab's layer years", G10), ("lab blind weights, same", BL), ("my cells, lab's layer years", pd.DataFrame(np.load(S + "roll_none.npy").astype(float), idx, cols)), ("my machine, lab's layer years", pd.DataFrame(np.load(S + "mach_none.npy").astype(float), idx, cols))):
    print(nm); f = simulate(X, "2022-01-01"); print("   alone", stats(f.ret)); print("   layered", stats(simulate(join(X), "2022-01-01").ret))
C1 = pd.read_parquet(LB + "data/cand_t1.parquet"); my = pd.read_parquet("data/cells.parquet"); order = ["live", "flow", "fc", "fco", "fr", "fcr", "all"]
key = lambda n: (lambda s, u, h, q: f"{order.index(s)}{ {'40+80':'a','80':'b','40+80+150':'c'}[u] }{q}{ {'7+14':'x','5+10+20':'y'}[h] }")(*n.split("|"))
C1 = C1.rename(columns=key); sh = lambda d: d.mean() / d.std() * 365 ** .5
print("cell return corr min/median", round(C1.corrwith(my).min(), 3), round(C1.corrwith(my).median(), 3))
for y in range(2022, 2027):
    a = sh(C1.loc["2020-09":f"{y-1}-12-31"]).nlargest(10).index; b = sh(my.loc["2020-09":f"{y-1}-12-31"]).nlargest(10).index
    c = lambda d, k: round(float(100 * ((1 + d.loc[str(y), k].mean(axis=1)).prod() - 1)), 1)
    print(y, "same picks", len(set(a) & set(b)), "| lab cells lab picks", c(C1, a), "my cells lab picks", c(my, a), "my cells my picks", c(my, b))
