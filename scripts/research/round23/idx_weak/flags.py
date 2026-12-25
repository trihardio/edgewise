"""Flags of this lab in the format of round21/vetoes/idx_flags.py (kind, code, d0 = close at which it is known, n sessions) -> data/flags.parquet.
issiout = thrown out of the sharia index ISSI at a half-yearly evaluation (idx.id member lists, December 2019 to June 2026). issiin = let in."""
import re, pathlib
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; RR = ME.parents[1]; B2 = RR / "round22/idx_books_2"
WHEN = dict(re.findall(r'"(\d{4}-\d\d-\d\d)": "(\d{4}-\d\d-\d\d)"', (B2 / "issi.py").read_text(encoding="utf-8")))
def members():
    names = {str(x)[:4] for x in np.load(B2 / "data/new/names.npy")}; M = {}
    for up, day in WHEN.items():
        best = set()
        for f in (B2 / "data/issi/txt").glob(up + "__*.txt"):
            if not re.search("issi", f.name, re.I) and up != "2021-06-14": continue
            t = f.read_text(encoding="utf-8"); t = re.split(r"(?i)konstituen yang keluar", t)[0] if f.name.count("Lamp") else t
            c = (set(re.findall(r"^\d+\t([A-Z]{4})\t", t, re.M)) or set(re.findall(r"\b[A-Z]{4}\b", t))) & names
            if len(c) > len(best): best = c
        M[pd.Timestamp(day)] = best
    return M
if __name__ == "__main__":
    M = members(); E = sorted(M); tr = np.load(B2 / "data/new/tr.npy", mmap_mode="r"); days = pd.DatetimeIndex(np.load(B2 / "data/new/days.npy")); pos = {str(x)[:4]: j for j, x in enumerate(np.load(B2 / "data/new/names.npy"))}
    first = np.where(tr.any(0), tr.argmax(0), 10**6); R = []
    for p, e in zip(E, E[1:]):
        d, dp = days.searchsorted(e), days.searchsorted(p)
        for k, cs in (("issiout", M[p] - M[e]), ("issiin", M[e] - M[p])):
            R += [(k, c, e, 60, pd.NaT, 1.) for c in sorted(cs) if tr[max(0, d - 10):d + 1, pos[c]].any() and first[pos[c]] <= dp - 20]
    F = pd.DataFrame(R, columns=["kind", "code", "d0", "n", "d1", "w"]); F["d1"] = pd.to_datetime(F.d1); F.to_parquet(ME / "data/flags.parquet"); print(F.groupby(["kind", "d0"]).size().unstack(0).to_string())
