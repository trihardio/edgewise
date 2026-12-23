"""Costs 2x and one session late on the corrected chain with the fresh season in it."""
import re; s = open("fresh.py").read(); s = s[:s.index("# my own model")]
for t_, a_, b_ in (("2x costs", "HC[q] + .0005", "2 * (HC[q] + .0005)"),):
    x = s.replace(a_, b_).replace('G2 = np.load("data/cmp.npz")["G2"]', 'G2 = grid(R, GR, a + W, W > 0, cost=2.)[0]').replace("pd.DataFrame(dict(date", "0 and pd.DataFrame(dict(date"); print(t_); exec(x)
