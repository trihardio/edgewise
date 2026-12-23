"""Shared bits for the one-idea-at-a-time tests: every line is a book at Rp 100m and Rp 1bn, plain and as the median of ten runs that miss one
signal in ten at random, so one lucky path cannot pass for an improvement. Every version tried is appended to data/tries.csv."""
from lib import *
import csv
LOG = ME / "data/tries.csv"
def rob(sl, n=10, start="2010-01-01", frm="2011", **kw):
    q = [run(sl, start=start, pskip=.1, seed=s + 1, **kw)[frm:] for s in range(n)]
    return np.median([[cagr(r), r.mean() / r.std() * 243 ** .5, dd(r), cagr(r) / dd(r), cagr(r) / ulcer(r), cagr(r[:"2018"]) / dd(r[:"2018"]), cagr(r["2019":]) / dd(r["2019":])] for r in q], 0)
def line(tag, sl, stage="", frm="2011", start="2010-01-01", caps=(1e8, 1e9), **kw):
    out = []
    for c in caps:
        r = run(sl, start=start, cap=c, **kw)[frm:]; v = rob(sl, start=start, frm=frm, cap=c, **kw); out.append((r, v))
        with open(LOG, "a", newline="") as f: csv.writer(f).writerow([stage, tag, f"{c:.0e}", frm, *(round(float(x), 3) for x in (cagr(r), r.mean() / r.std() * 243 ** .5, dd(r), cagr(r) / dd(r), *v))])
    print(f"{tag:38s}" + " || ".join(f"{cagr(r):5.1f} {r.mean() / r.std() * 243 ** .5:.2f} {dd(r):4.1f} {cagr(r) / dd(r):.2f} | med {v[0]:5.1f} {v[1]:.2f} {v[2]:4.1f} {v[3]:.2f} upi {v[4]:.1f} h1 {v[5]:.2f} h2 {v[6]:.2f}" for r, v in out), flush=True)
    return out[0][0]
