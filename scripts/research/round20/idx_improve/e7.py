"""Stage 8: the gate by sector. A stock may be bought when its own sector is rising, whatever the market does, or both."""
from ex import *; from facts import *; from parkd import parked
np.seterr(all="ignore"); S = "8 sector gate"; w = lambda s, x, **k: {**s, "wt": x, **k}; kw = dict(rate=parked()["rp"]); br = np.nan_to_num(m("br"))[:, None]; sb = np.nan_to_num(secbreadth())
print("sectors", dict(zip(*np.unique(m("sec")[m("U")[-250:].any(0)], return_counts=True))))
LN, NN = leaders(gate=-1.), neural(gate=-1.); base = lambda g, mu=None: [w(LN, .5, score=np.where(g, LN["score"], np.nan).astype("float32"), mult=mu), w(NN, .5, score=np.where(g, NN["score"], np.nan).astype("float32"), mult=mu)]
line("market>.4 (base)", base(br > .4), S, **kw)
for a in (.4, .5, .6, .7): line(f"sector>{a}", base(sb > a), S, **kw)
for a in (.5, .6, .7, .8): line(f"market>.4 or sector>{a}", base((br > .4) | (sb > a)), S, **kw)
for a in (.3, .4, .5): line(f"market>.4 and sector>{a}", base((br > .4) & (sb > a)), S, **kw)
for b, a in ((.25, .5), (.25, .6), (.3, .5), (.3, .6)): line(f"market>{b} and sector>{a}", base((br > b) & (sb > a)), S, **kw)
m1 = ones(np.clip(.5 + 4 * (br - .4), .5, 1.5)); line("size by market breadth", base(br > .4, m1), S, **kw)
for lo, sl in ((.5, 2.), (.5, 3.), (.3, 3.)): mu = np.clip(lo + sl * (sb - .4), lo, 1.5).astype("float32"); line(f"size by sector breadth {lo}+{sl}(s-.4)", base(br > .4, mu), S, **kw)
av = (br + sb) / 2; 
for lo, sl in ((.5, 3.), (.5, 4.)): mu = np.clip(lo + sl * (av - .4), lo, 1.5).astype("float32"); line(f"size by the mean of both {lo}+{sl}", base(br > .4, mu), S, **kw); line(f"  and gate on the mean>.4", base(av > .4, mu), S, **kw); line(f"  and gate market>.4 or sector>.6", base((br > .4) | (sb > .6), mu), S, **kw)
