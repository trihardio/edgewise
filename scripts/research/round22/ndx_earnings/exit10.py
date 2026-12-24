"""Echo at the auction, out at 10:00, 10:30 or 12:00 with a market order instead of the closing auction. Plain rule > 2, under $100m a day; rt = 5 bps in + 10, 15 or 20 out."""
from echo import *
Rp = np.array(R); g = v[(v.spm.abs() > 2) & (v.dv < 1e8)].copy(); g = g[~((g.spm < 0) & (Rp[g.t - 1, g.q] <= -.10))]; g["x10"] = g.r_o30 - g.r_o60; g["x945"] = g.r_o30 - g.r_o45; g["x935"] = g.r_o30 - g.r_o35
show("close, 10", run(g, g.spm, px="r_o30", rt=10e-4))
for c in ("x935", "x945", "x10"):
    for rt in (15e-4, 20e-4, 25e-4): show(f"out {c} rt{rt * 1e4:.0f}", run(g, g.spm, px=c, rt=rt))
