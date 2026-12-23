"""Own reader of MSCI's public lists for Indonesia -> events.csv (review, announce, effective, name, list, side)."""
import re, zlib, pathlib, csv
from datetime import datetime
ME = pathlib.Path(__file__).resolve().parent; RAW = ME.parents[3] / "data/results/research/idx_round13/w3_events/msci_raw"
LIT = re.compile(rb"\(((?:\\.|[^\\()])*)\)"); SHOW = re.compile(rb"(\[(?:[^\]\\(]|\\.|\((?:\\.|[^\\)])*\))*\])\s*TJ|(\((?:\\.|[^\\)])*\))\s*Tj", re.S)
esc = lambda b: re.sub(rb"\\(\d{3}|.)", lambda m: bytes([int(m[1], 8)]) if m[1].isdigit() else m[1], b, flags=re.S)


def lines(raw):
    out = []
    for m in re.finditer(rb"stream\r?\n", raw):
        try: s = zlib.decompressobj().decompress(raw[m.end():])
        except zlib.error: continue
        out += [b"".join(esc(x) for x in LIT.findall(a or b)).decode("latin-1") for a, b in SHOW.findall(s)]
    return out


def main():
    rows = []
    for f in sorted(RAW.glob("*.pdf")):
        L = lines(f.read_bytes()); T = " ".join(L)
        ann = re.search(r"Geneva,\s+(\w+ \d+, \d{4})", T)[1]; eff = re.search(r"as of the close of (?:business on )?(\w+ \d+, \d{4})", T)[1]
        n = re.search(r"INDONESIA\s+(\d+)\s+(\d+)", T); want = (int(n[1]), int(n[2])) if n else (0, 0)
        got = [[], []]
        if "MSCI INDONESIA INDEX" in L:
            for l in L[L.index("MSCI INDONESIA INDEX") + 2:]:
                if re.fullmatch(r"MSCI .* INDEX(ES)?\s*", l) or l.startswith("Region"): break
                if l.startswith(("Page", "MSCI Global", "\xa9")) or l.strip().isdigit(): continue
                for k, s in enumerate((l[:40].strip(), l[40:].strip())):
                    if s and s != "None": got[k].append(s)
        if (len(got[0]), len(got[1])) != want: print("COUNT MISMATCH", f.name, want, got)
        d = lambda s: datetime.strptime(s, "%B %d, %Y").date()
        for k, side in enumerate(("ADD", "DEL")):
            for s in got[k]: rows.append([f.stem[:5], d(ann), d(eff), f.stem[-2:], side, s])
        if not rows or rows[-1][0] != f.stem[:5] or not sum(want): rows.append([f.stem[:5], d(ann), d(eff), f.stem[-2:], "NONE", ""])
    rows.sort(key=lambda r: (r[2], r[3], r[4], r[5]))
    csv.writer(open(ME / "msci_lists.csv", "w", newline="", encoding="utf-8")).writerows([["review", "announce", "effective", "list", "side", "name"]] + rows)
    print(len(rows), "rows", len({r[0] for r in rows}), "reviews")


if __name__ == "__main__": main()
