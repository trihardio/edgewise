from hm import *
for Y in YEARS:
    c = Chunk(Y, dec=True); i, t = np.nonzero((np.abs(c.net) > .6)); print(Y, [(c.cols[a], str(c.idx[b])[5:13], round(float(c.net[a, b]), 2), int(c.u[a, max(b - 1, 0)])) for a, b in zip(i, t)][:12])
