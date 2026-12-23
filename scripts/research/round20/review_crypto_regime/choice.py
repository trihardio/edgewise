"""Does the January choice survive small changes of the inputs? Same 32-version menu, chosen on earlier years only, on every mix of state build and fill."""
from stress import *
M4 = {"all": ("IB", "IC", "PS"), "IB": ("IB",), "IC": ("IC",), "PS": ("PS",)}
def ls_():
    s = pd.read_parquet(H.parent / "crypto_regime/data/state_all.parquet").p; s.index = s.index.tz_localize(U_); return s.shift(-1, freq="D")
U_ = "UTC"; Us = pickle.load(open(f, "rb")); dv = {c: dvol_rank(c) for c in ("BTC", "ETH")}; dv2 = {c: dvol_rank(c, "2021-03-24") for c in ("BTC", "ETH")}
SS = {"my state": load_state(), "lab state": ls_(), "lab definition rebuilt": pd.read_parquet(H / "data/state_labdef.parquet").state}
o = []
for sn, s in SS.items():
    for un in ("pre", "post", "hit", "2x"):
        r, pk = chain(Us[un], s, dv); show(f"{sn}, {un}", r); a = stat(r); o.append((a["cagr"], a["sh"], a["dd"])); print("      ", " / ".join(f"{y}:{v[0]} {v[1]} {'Fri' if v[2] else 'day'}" for y, v in pk.items()))
        if un == "pre" and sn == "my state": r.rename("ret").rename_axis("date").to_csv(H / "data/chain_mystate.csv")
        if un == "post" and sn == "lab definition rebuilt": r.rename("ret").rename_axis("date").to_csv(H / "data/chain_labdef_post.csv")
a = np.array(o); print("rolling choice over 12 builds: yearly", a[:, 0].min(), np.median(a[:, 0]).round(2), a[:, 0].max(), "| sharpe", a[:, 1].min(), np.median(a[:, 1]).round(2), a[:, 1].max(), "| worst fall", a[:, 2].min(), np.median(a[:, 2]).round(1), a[:, 2].max())
# no choosing: the average of the whole menu, and how good each version was
for sn, s in SS.items():
    V = {v: curve(Us["post"], keys(s, dv, v[1]), v[0], v[2]) for v in MENU}; av = sum(V.values()) / len(V); show(f"average of all 32, {sn}, post fill", av["2021":]); V2 = {v: curve(Us["2x"], keys(s, dv, v[1]), v[0], v[2]) for v in MENU}; show("   the same at 2x costs", (sum(V2.values()) / 32)["2021":]); H_ = {v: curve(Us["hit"], keys(s, dv, v[1]), v[0], v[2]) for v in MENU}; show("   real prints, worst price of the hour", (sum(H_.values()) / 32)["2021":])
    q = [(stat(x)["cagr"], stat(x)["sh"], stat(x)["dd"]) for x in V.values()]; q = np.array(q); print("   32 versions 2021+: yearly min/median/max", q[:, 0].min(), np.median(q[:, 0]).round(2), q[:, 0].max(), "sharpe", q[:, 1].min(), np.median(q[:, 1]).round(2), q[:, 1].max(), "dd median/max", np.median(q[:, 2]).round(1), q[:, 2].max())
    if sn == "my state": av["2021":].rename("ret").rename_axis("date").to_csv(H / "data/avg32_mystate_post.csv")
# Treasury bills, and the 2021 half that leans on the volatility stand-in
r = chain(Us["pre"], SS["my state"], dv2)[0]; show("my choice, true DVOL only", r)
x = curve(Us["pre"], keys(SS["my state"], dv)); on = x[x != 0]["2021":]; print("open days by quarter", (x["2021":] != 0).groupby(x["2021":].index.to_period("Q")).sum().loc[lambda z: z > 0].to_dict())
