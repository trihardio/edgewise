"""Do a country's export prices (futures) lead its currency? Fixed, rounded net export weights in % of GDP; signal at the close of day t, filled at the fixing of t+1 or later (lag 2)."""
import sys; from t_fx3 import *
TT = dict(AUD=dict(COPPER=3, GAS_US=1, GOLD=1, WHEAT=.4, LIVECOW=.6), NZD=dict(LIVECOW=2, CRUDE_W=-2), CAD=dict(CRUDE_W=3, GAS_US=.5, GOLD=.6, WHEAT=.4, COPPER=.3), NOK=dict(CRUDE_W=9, HEATOIL=4), MXN=dict(CRUDE_W=.8, SILVER=.3), BRL=dict(SOYBEAN=1.5, CRUDE_W=.6, COFFEE=.3, SUGAR11=.6, CORN=.3, COPPER=1.2),
          CLP=dict(COPPER=10, CRUDE_W=-3), COP=dict(CRUDE_W=5, COFFEE=.8, GOLD=.5), ZAR=dict(PLAT=2, GOLD=2, PALLAD=1, CRUDE_W=-3), IDR=dict(SOYOIL=2, GAS_US=.8, COPPER=.6, CRUDE_W=-1.2), MYR=dict(SOYOIL=3, HEATOIL=2), THB=dict(CRUDE_W=-6, SUGAR11=.5, GOLD=-1), INR=dict(CRUDE_W=-4, GOLD=-1.7), KRW=dict(CRUDE_W=-6.5),
          PHP=dict(CRUDE_W=-3), TRY=dict(CRUDE_W=-4, GOLD=-.7), JPY=dict(CRUDE_W=-3.2), EUR=dict(CRUDE_W=-2), GBP=dict(CRUDE_W=-.4), CHF=dict(CRUDE_W=-.8), SEK=dict(CRUDE_W=-1.5, COPPER=.3), PLN=dict(CRUDE_W=-2.5, COPPER=.3), HUF=dict(CRUDE_W=-4), CZK=dict(CRUDE_W=-3), ILS=dict(CRUDE_W=-2), CNY=dict(CRUDE_W=-1.5, COPPER=-1, SOYBEAN=-.3))
m, p = B.L.load(ext=True); r = (p["chg"] / p["px"].abs().shift().clip(lower=5e-4)).clip(-.3, .3); r = r.reindex(days).fillna(0)
tot = pd.DataFrame({c: sum(r[k] * w for k, w in q.items()) for c, q in TT.items()}).cumsum(); out = []
def go(nm, z, every):
    for un, U in dict(G10=G, EM=E, ALL=list(R)).items():
        q = sig(z, U); y = fxp.runm(q, R[U], fxp.BP, every=every, off=None); y0 = fxp.runm(q, R[U], fxp.BP, k=0, every=every, off=None); B.log("fx_tot", f"{nm} e{every} {un}", y["1996":]); out.append([nm, every, un, B.sr(y0["1996":]), B.sr(y["1996":]), B.sr(y["1996":"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":])])
if __name__ == "__main__":
  for n, ev in ((5, 5), (21, 5), (21, 21), (63, 21), (252, 21)): go(f"tot{n}", tot.diff(n), ev)
if __name__ == "__main__":
  z = tot.diff(21); fx = np.log(S).diff(21); go("tot21 not yet in the currency", rk(z.where(ok[z.columns])) - rk(fx.where(ok)), 21); z = tot.diff(252); go("tot252+carry", rk(z.where(ok[z.columns])) + rk(T["carry"].where(ok)), 21); go("tot252+carry+hike", rk(z.where(ok[z.columns])) + rk(T["carry"].where(ok)) + rk(T["hike252"].where(ok)), 21)
if __name__ == "__main__": print(pd.DataFrame(out, columns="sig every u gross net 96-09 10-17 18-26".split()).round(2).to_string(index=False))
