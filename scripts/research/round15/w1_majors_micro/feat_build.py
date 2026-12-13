"""Build and cache the causal feature frames (out/feat_<SYM>.parquet).  ../../../../.venv/bin/python feat_build.py"""
import lib

for s in lib.SYMS:
    F = lib.Sym(s, feats=True).F
    F.to_parquet(lib.OUT / f"feat_{s}.parquet")
    print(s, F.shape, F.index.min(), F.index.max(), "oi rows", int(F["zoi30"].notna().sum()), "oi_ok", int(F["oi_ok"].sum()))
