"""Chinese commodity futures as a panel: the contract with the most open interest is held, rolled forward only, never into its last month before delivery."""
from lib import *
TICK = dict(CU=10, AL=5, ZN=5, PB=5, NI=10, SN=10, AU=.02, AG=1, RB=1, HC=1, SS=5, BU=1, RU=5, FU=1, SP=2, AO=1, BR=5, WR=1, SC=.1, LU=1, NR=5, I=.5, J=.5, JM=.5, M=1, Y=2, P=2, A=1, C=1, CS=1, JD=1, LH=5, L=1, V=1, PP=1, EG=1, EB=1, PG=1, RR=1, FB=.5,
            TA=2, MA=1, SR=1, CF=5, OI=1, RM=1, FG=1, SA=1, UR=1, AP=1, CJ=5, SF=2, SM=2, PF=2, PK=2, PX=2, SH=1, CY=5, ZC=.2, SI=5, LC=20, PS=5)
OLD_TICK = dict(BU=2, L=5, V=5, LC=50, TA=2)      # coarser in earlier years; used for the whole history, so costs are not flattered
GR = {"steel": "RB HC I J JM SF SM SS WR ZC", "base": "CU AL ZN NI PB SN AO SI LC PS", "precious": "AU AG", "energy": "SC FU LU BU PG", "chemicals": "TA MA PP L V EG EB SA FG UR PF PX SH SP RU NR BR", "oilseeds": "M Y P OI RM A", "farm": "C CS SR CF CY JD AP CJ LH PK RR FB"}
CSEC = {p: g for g, s in GR.items() for p in s.split()}
CNAME = dict(CU="Copper", AL="Aluminium", ZN="Zinc", PB="Lead", NI="Nickel", SN="Tin", AU="Gold", AG="Silver", RB="Rebar", HC="Hot-rolled coil", SS="Stainless steel", BU="Bitumen", RU="Rubber", FU="Fuel oil", SP="Pulp", AO="Alumina", BR="Butadiene rubber", SC="Crude oil", LU="Low-sulphur fuel oil", NR="Rubber TSR20",
             I="Iron ore", J="Coke", JM="Coking coal", M="Soybean meal", Y="Soybean oil", P="Palm oil", A="Soybeans No.1", C="Corn", CS="Corn starch", JD="Eggs", LH="Live hogs", L="LLDPE", V="PVC", PP="Polypropylene", EG="Ethylene glycol", EB="Styrene", PG="LPG", TA="PTA", MA="Methanol", SR="Sugar", CF="Cotton",
             OI="Rapeseed oil", RM="Rapeseed meal", FG="Glass", SA="Soda ash", UR="Urea", AP="Apples", CJ="Red dates", SF="Ferrosilicon", SM="Silicon manganese", PF="Polyester fibre", PK="Peanuts", PX="Paraxylene", SH="Caustic soda", CY="Cotton yarn", ZC="Thermal coal", SI="Industrial silicon", LC="Lithium carbonate", PS="Polysilicon", WR="Wire rod", RR="Rice", FB="Fibreboard")
def one(p):
    x = pd.read_parquet(D / f"cn/{p}.parquet"); x = x[x.c > 0].drop_duplicates(["d", "k"]); g = {a: x.pivot(index="d", columns="k", values=a).sort_index() for a in ("c", "h", "l", "v", "p")}
    P, V, O = g["c"], g["v"].fillna(0), g["p"].fillna(0); ks = P.columns.to_numpy(); ix = P.index; mon = (ix.year * 12 + ix.month).to_numpy()
    ok = (ks[None, :] - mon[:, None] >= 2) & P.notna().to_numpy(); Oa = np.where(ok, O.to_numpy(), -1.); main = np.full(len(ix), -1); far = np.full(len(ix), -1)
    for t in range(len(ix)):
        if Oa[t].max() <= 0: main[t] = main[t - 1] if t and main[t - 1] >= 0 and ok[t, main[t - 1]] else -1; continue
        j = int(Oa[t].argmax())
        if t and main[t - 1] >= 0 and ok[t, main[t - 1]] and (j < main[t - 1]): j = main[t - 1]          # never roll back
        main[t] = j; q = Oa[t].copy(); q[:j + 1] = -1
        if q.max() > max(.01 * Oa[t].max(), 50): far[t] = int(q.argmax())
        else:
            q = Oa[t].copy(); q[j:] = -1                                                                   # no later contract trades yet: use an earlier one
            if q.max() > max(.01 * Oa[t].max(), 50): far[t] = int(q.argmax())
    p_ = P.ffill(limit=5).to_numpy(); R = np.full(len(ix), np.nan); S = R.copy(); K = R.copy(); L = np.zeros(len(ix), bool); roll = np.zeros(len(ix)); PX = R.copy(); VV = R.copy(); hi, lo = g["h"].to_numpy(), g["l"].to_numpy()
    for t in range(2, len(ix)):
        a, b = main[t], far[t]
        if a >= 0: PX[t] = p_[t, a]; VV[t] = V.iat[t, a]
        if a >= 0 and b >= 0 and p_[t, a] > 0 and p_[t, b] > 0: K[t] = np.log(p_[t, a] / p_[t, b]) * 12 / (ks[b] - ks[a])
        h = main[t - 2]                                                                                     # chosen at the close two days back, switched at yesterday's close
        if h < 0: continue
        R[t] = p_[t, h] / p_[t - 1, h] - 1; L[t] = not (hi[t, h] > lo[t, h]) or V.iat[t, h] == 0; roll[t] = t > 2 and main[t - 3] >= 0 and main[t - 3] != h
        f = far[t - 2]
        if f >= 0 and p_[t - 1, f] > 0: S[t] = (R[t] - (p_[t, f] / p_[t - 1, f] - 1)) * np.sign(ks[f] - ks[h])
    return pd.DataFrame(dict(r=R, k=K, s=S, px=PX, v=VV, lock=L, roll=roll, oi=O.sum(axis=1).to_numpy()), ix)
def cn_panel(minvol=10000):
    f = D / "cn_panel.pkl"
    if not f.exists():
        Z = {p: one(p) for p in TICK if (D / f"cn/{p}.parquet").exists()}; pd.to_pickle(Z, f)
    Z = pd.read_pickle(f); ix = pd.DatetimeIndex(sorted(set().union(*[z.index for z in Z.values()]))); n = pd.Series(1, ix).groupby(ix).sum(); g = lambda a: pd.DataFrame({p: z[a] for p, z in Z.items()}).reindex(ix)
    r, k, s, px, v, lock, roll, oi = (g(a) for a in ("r", "k", "s", "px", "v", "lock", "roll", "oi")); ok = v.rolling(20, min_periods=10).mean() >= minvol
    tick = pd.Series({p: OLD_TICK.get(p, TICK[p]) for p in Z}); c = (tick / px.ffill()) + 1e-4; return dict(r=r, k=k.ffill(limit=5), s=s, px=px.where(ok), raw=px, lock=lock.fillna(True).astype(bool), cost=c, roll=roll.fillna(0), oi=oi, ok=ok)
def cn_run(W, z, q=1.):
    """Fill at the close of the next day, not on a day the contract was locked at one price or did not trade; two sides are paid at each roll."""
    T = W.shift(1).where(~z["lock"].reindex(W.index)[W.columns]).ffill().fillna(0); h = T.shift(1).fillna(0); c = z["cost"].reindex(W.index)[W.columns].fillna(.002); r = z["r"].reindex(W.index)[W.columns]
    return (h * r.fillna(0) - q * h.diff().abs().fillna(0) * c - q * h.abs() * z["roll"].reindex(W.index)[W.columns] * 2 * c).sum(axis=1)
if __name__ == "__main__":
    z = cn_panel(); r = z["r"]; print(r.shape, r.index[0], r.index[-1], "products", list(r))
    print("tradable products by year", z["ok"].groupby(r.index.year).sum().gt(100).sum(axis=1).to_dict()); print("days a year", r.notna().any(axis=1).groupby(r.index.year).sum().to_dict())
    print("share of flat days by year", (r == 0).where(z["ok"]).stack().groupby(level=0).mean().groupby(r.index.year).mean().round(3).to_dict()); print("locked share", round(float(z["lock"].where(z["ok"]).stack().mean()), 4))
    b = r.where(z["ok"]).abs().stack(); print("moves above 12%:", b[b > .12].round(3).to_dict() if (b > .12).sum() < 25 else int((b > .12).sum())); print("cost a side, bp", (z["cost"].where(z["ok"]).mean() * 1e4).round(1).to_dict())
    print("rolls a year", (z["roll"].where(z["ok"]).mean() * 244).round(1).to_dict())
