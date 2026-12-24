from hm import *
c = Chunk(2024); F = Grammar(1).many(100); t = time.time(); G, C = c.score(F); w = time.time() - t; print("100 formulas", round(w, 1), "s; median gross", np.median(G.sum(1)), "cost", np.median(C.sum(1)))
t = time.process_time(); c.score(F[:40], 1); print("cpu per formula", round((time.process_time() - t) / 40, 3))
