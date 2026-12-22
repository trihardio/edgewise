"""Everything sim() needs as plain float32 arrays on disk (sessions from 2004, stocks that were ever tradable), so a run needs little memory."""
from sim import *
if __name__ == "__main__":
    P, F, S = setup19(); i0 = P["idx"].searchsorted(pd.Timestamp("2004-01-01")); col = F["U"].any(axis=0); D = ME / "data/np"; D.mkdir(exist_ok=True)
    for g, d in (("P", P), ("F", F), ("S", S)):
        for k, v in d.items():
            if k in ("idx",): continue
            v = np.asarray(v)
            if k == "cols": v = v[col]
            elif v.ndim == 2: v = v[i0:][:, col]
            else: v = v[i0:]
            np.save(D / f"{g}_{k}.npy", v.astype("float32") if v.dtype.kind == "f" else (v.astype(str) if v.dtype.kind == "O" else v))
    np.save(D / "P_idx.npy", P["idx"][i0:].to_numpy().astype("datetime64[ns]")); print("stocks", int(col.sum()), "sessions", len(P["idx"]) - i0)


def fast():
    out = {"P": {}, "F": {}, "S": {}}
    for f in sorted((ME / "data/np").glob("*.npy")): g, k = f.stem.split("_", 1); out[g][k] = np.asarray(np.load(f, mmap_mode="r"))
    out["P"]["idx"] = pd.DatetimeIndex(out["P"]["idx"]); return out["P"], out["F"], out["S"]
