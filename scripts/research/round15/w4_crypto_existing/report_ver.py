"""Itemised pass-rule report of one version: python report_ver.py FAM TAG VERSION INTRADAY(0/1) [parent-tag]"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import an, h, numpy as np, pandas as pd

def run(fam, tag, ver, intraday, quiet=False):
    d = an.load(fam, tag, ver)
    t, ctr = an.r_cols(d, intraday)
    res = an.passrule(t, ctr, intraday=intraday)
    ys = t[~t.x2]
    perY = ys.groupby("year")["R"].agg(["count", "mean"]).round(3)
    lab = {k: an.fmt(an.cell(g, boot=False)) for k, g in ys[ys.split == "validation"].groupby("lab")}
    return t, ctr, res, perY, lab

if __name__ == "__main__":
    fam, tag, ver, intr = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "1"
    t, ctr, res, perY, lab = run(fam, tag, ver, intr)
    print(ver, "design  ", an.fmt(res["design"]), "| ctl", res["ctl_d"])
    print(ver, "valid   ", an.fmt(res["validation"]), "| ctl", res["ctl_v"], "| ex3c10d", res["validation"].get("ex3c10d"))
    print("years", res["years"])
    for k, v in res["items"].items(): print("  ", "OK " if v else "NO ", k)
    print("PASS" if res["pass"] else "no pass")
    print("validation by shared label:", lab)
