import numpy as np

def events(cond, gap=24):
    ev = []
    for j in range(cond.shape[1]):
        last = -10**9
        for t in np.flatnonzero(cond[:, j]):
            if t - last >= gap and t < len(cond) - 80:
                ev.append((t, j))
            last = t
    return np.array(ev).reshape(-1, 2)
