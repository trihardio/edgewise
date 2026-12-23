"""Event simulator: slots of equal size, one position a coin, entry at the open of hour t, exit at the open after `hold` hours, BTC hedge, taker costs."""
from core import *
O = L("open", "r"); CL = L("close", "r"); FU = L("fund", "r"); BB = L("beta_btc", "r"); OB = np.asarray(O[BTC]).astype(float); FB = np.nan_to_num(np.asarray(FU[BTC])).astype(float)
def sim(t, i, s, hold, slots=10, hedge=True, k=1.0, stop=None, delay=0, wt=None):
    """t,i,s arrays sorted by time then priority. Returns hourly pnl (fraction of equity), trades frame."""
    pnl = np.zeros(T); busy = {}; tr = []; hold = np.broadcast_to(hold, len(t)); f = 1/slots
    for n in range(len(t)):
        a, c, sg, H = int(t[n])+delay, int(i[n]), float(s[n]), int(hold[n])
        if a+H >= T: continue
        for q in [q for q, v in busy.items() if v <= a]: del busy[q]
        if c in busy or len(busy) >= slots: continue
        p = np.asarray(O[c, a:a+H+1]).astype(float); p0 = p[0]
        if not np.isfinite(p0): continue
        if not np.isfinite(p).all(): m = int(np.flatnonzero(~np.isfinite(p))[0]); p = np.append(p[:m], float(CL[c, a+m-1])); H = m
        if stop is not None:
            z = np.flatnonzero(sg*(p/p0-1) < -stop); 
            if len(z): H = int(z[0]); p = p[:H+1]
        w = f*(1 if wt is None else wt[n]); fu = np.nan_to_num(np.asarray(FU[c, a+1:a+H+1])).astype(float); g = w*sg*np.diff(p)/p0-w*sg*fu*p[1:]/p0; co = k*w*float(COST[c]); g[0] -= co; g[-1] -= co*p[-1]/p0
        if hedge:
            b = float(np.clip(np.nan_to_num(BB[c, a//24], nan=1.), 0, 2.5)); q = OB[a:a+H+1]; g += -w*sg*b*(np.diff(q)/q[0]-FB[a+1:a+H+1]); g[0] -= k*w*b*COST[BTC]; g[-1] -= k*w*b*COST[BTC]
        pnl[a:a+H] += g; busy[c] = a+H; tr.append((a, c, sg, H, g.sum()/w, sg*(p[-1]/p0-1)))
    return pnl, pd.DataFrame(tr, columns="t i s hold net gross_leg".split())
def daily(pnl): return pnl.reshape(-1, 24).sum(1)
