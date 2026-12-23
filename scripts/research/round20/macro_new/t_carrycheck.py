"""Was the carry really paid? Exchange-traded currency futures (real prices to March 2024) against my returns built from central bank rates, per currency, mean % a year over the same days."""
from t_fx6 import *
m_, p_ = B.L.load(maxcost=9); print([c for c in m_.index if m_.cls[c] == "FX"]); mp = dict(BRE="BRL", MXP="MXN", CZK="CZK", PLN="PLN", INR="INR", KRWUSD="KRW", CLP="CLP", ZAR="ZAR", AUD="AUD", NZD="NZD", GBP="GBP", EUR="EUR", CAD="CAD", CHF="CHF", JPY="JPY", SEK="SEK", NOK="NOK"); rows = []
for f, c in mp.items():
    if f not in p_["chg"]: continue
    y = (p_["chg"][f] / p_["px"][f].shift(1).abs()).clip(-.3, .3)[:"2024-03-28"]; d = pd.concat([y.rename("fut"), R[c].rename("mine"), spotr[c].rename("spot")], axis=1).dropna()["1996":]; q = d.resample("ME").sum(); k = q.fut - q.mine
    rows.append([f, str(d.index[0])[:7], len(d), q.corr().iloc[0, 1], *(q.mean() * 1200), (q.mine - q.spot).mean() * 1200, k.mean() * 1200, k.mean() / k.std() * np.sqrt(len(k))])
print(pd.DataFrame(rows, columns="future from days corrM fut%yr mine%yr spot%yr carry%yr fut-mine t".split()).round(2).to_string(index=False))
