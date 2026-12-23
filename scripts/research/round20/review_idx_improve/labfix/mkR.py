"""The true quoted price the lab meant to use: its R.npy was overwritten by r.npy (daily returns) because this Mac's disk does not tell R from r."""
import numpy as np, pandas as pd, pathlib
ME=pathlib.Path(__file__).resolve().parent; z=np.load(ME.parents[2]/"round19/ml_idx/data/px.npz",allow_pickle=True); idx=pd.DatetimeIndex(z["idx"]); i0=idx.searchsorted(pd.Timestamp("2006-01-01")); col=np.where(z["U"][i0:].any(0))[0]
R=np.ascontiguousarray(z["R"][i0:][:,col].astype("float32")); np.save(ME/"data/np/Rq.npy",R); D=ME/"data/np"; g=lambda n: np.load(D/f"{n}.npy",mmap_mode="r"); bad,O,U,tr=(np.asarray(g(n)) for n in ("R","O","U","tr")); C=np.asarray(g("C"))
assert list(np.load(D/"cols.npy",allow_pickle=True))==list(z["cols"][col]); r=np.nan_to_num(C[1:]/C[:-1]-1); print("R.npy equals the daily return:",np.nanmax(abs(bad[1:]-r))<1e-5,"| true R of last row, first 5",R[-1,:5],"file has",bad[-1,:5])
yr=idx[i0:].year.to_numpy(); k=(U[:-1]&tr[1:]&(yr[1:]>=2011)[:,None]); z0=(bad[:-1]<=0)&(bad[1:]==0); print("tradable stock-days whose buy the engine skips because that day will close flat: %.1f%%"%(100*z0[k].mean()))
fwd=C[1:]/O[1:]-1; h=np.minimum(np.arange(len(C)-1)+20,len(C)-2)
f20=C[1:][np.minimum(np.arange(len(C)-1)+20,len(C)-2)]/O[1:]-1; m=k&np.isfinite(f20); print("20-session return from that open: skipped %.2f%%, kept %.2f%%"%(100*np.mean(np.clip(f20[m&z0],-.9,3)),100*np.mean(np.clip(f20[m&~z0],-.9,3))))
