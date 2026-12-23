"""How the big facts file is laid out: footer of a sibling file, then a walk over the page headers of the part on disk."""
import sys, collections, pyarrow.parquet as pq
from pathlib import Path
R = Path(__file__).resolve().parents[2]; S = R / "round19/us_factory/data/facts/EntityCommonStockSharesOutstanding.parquet"; B = Path(__file__).parent / "data/facts/Facts_UsGaap.parquet"
m = pq.ParquetFile(S).metadata; print("sibling: groups", m.num_row_groups, "rows", m.num_rows, "footer", m.serialized_size); g = m.row_group(0)
for i in range(m.num_columns): c = g.column(i); print(c.path_in_schema, c.physical_type, c.compression, c.total_compressed_size, c.encodings, c.is_stats_set)
b = B.read_bytes(); pos = 4
def rd(p):
    x = s = 0
    while 1:
        y = b[p]; p += 1; x |= (y & 127) << s; s += 7
        if y < 128: return x, p
zz = lambda x: (x >> 1) ^ -(x & 1)
def struct(p):
    """thrift compact struct -> {id: value}"""
    out, fid = {}, 0
    while 1:
        h = b[p]; p += 1
        if h == 0: return out, p
        d, ty = h >> 4, h & 15
        if d: fid += d
        else: x, p = rd(p); fid = zz(x)
        v, p = val(ty, p); out[fid] = v
def val(ty, p):
    if ty == 1: return True, p
    if ty == 2: return False, p
    if ty == 3: return b[p], p + 1
    if ty in (4, 5, 6): x, p = rd(p); return zz(x), p
    if ty == 7: return None, p + 8
    if ty == 8: n, p = rd(p); return b[p:p + n], p + n
    if ty in (9, 10):
        h = b[p]; p += 1; n = h >> 4
        if n == 15: n, p = rd(p)
        o = []
        for _ in range(n): v, p = val(h & 15, p); o.append(v)
        return o, p
    if ty == 12: return struct(p)
    raise ValueError(ty)
pages = []
while pos < len(b) - 2000:
    h, q = struct(pos); pages.append((pos, h[1], h[3], h.get(5, h.get(8, h.get(7, {}))).get(1), q - pos)); pos = q + h[3]
print("pages", len(pages), "covered", pos); print([p[1:] for p in pages[:60]])
