from rot import *
R = np.zeros((len(VERS), T), np.float32); W = np.empty((T, N))
for j, v in enumerate(VERS): R[j] = sim(weights(v, W))[0]
a0 = ybounds(2020)[0]; r = chain(R)[0]; print("with absent coins", N, stats(r, dates[a0:]))
