import numpy as np
z=np.load('data/panel.npz')
for k in ('R','P','O','DV'): np.save(f'data/{k}.npy', np.asfortranarray(z[k])); print(k,flush=True)
np.savez('data/meta.npz', **{k:z[k] for k in ('days','ciks','LAST','SRC','END','YS')})
