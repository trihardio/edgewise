"""Re-run X2 v0 and p5d on design (bars sealed) and compare with round16's saved numbers."""
import json, os
os.environ["SEAL"] = "1"; os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import passrun  # noqa: E402

SPECS = {"v0": {"name": "X2-v0"},
         "v1": {"name": "X2-p1d", "size": "tilt_S"},
         "v4": {"name": "X2-p4f", "size": "tilt_S", "p": {"be_r": 1.5}},
         "v5": {"name": "X2-p5d", "size": "tilt_S", "p": {"be_r": 1.5, "part_r": 1.25}}}

if __name__ == "__main__":
    for v, spec in SPECS.items():
        t = passrun.run_spec("x2", spec, "design")
        t.to_parquet(passrun.lib.HERE / "out" / f"design_{v}.parquet")
        for sl in ("choose", "check"):
            a = passrun.score_slice("x2", t, sl)
            print(v, sl, {k: a[k] for k in ("n", "meanR", "win", "be_win", "pf", "ret_yr", "dd", "n_yr")})
