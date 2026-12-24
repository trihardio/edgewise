"""Smallest reader for old .xls sheets (OLE2 + BIFF8): rows(path) -> list of {column: value}, one per sheet row. No extra package needed."""
import struct


def stream(b):
    ss = 1 << struct.unpack_from("<H", b, 30)[0]; ms = 1 << struct.unpack_from("<H", b, 32)[0]
    nfat, dirs = struct.unpack_from("<I", b, 44)[0], struct.unpack_from("<I", b, 48)[0]; cut, mf, _, dif, nd = struct.unpack_from("<5I", b, 56)
    sec = lambda i: b[(i + 1) * ss:(i + 2) * ss]; D = list(struct.unpack_from("<109I", b, 76))
    while nd and dif < 0xFFFFFFFA: x = struct.unpack(f"<{ss // 4}I", sec(dif)); D += x[:-1]; dif = x[-1]; nd -= 1
    fat = [v for i in D[:nfat] if i < 0xFFFFFFFA for v in struct.unpack(f"<{ss // 4}I", sec(i))]

    def chain(i, f, get):
        out = []
        while i < 0xFFFFFFFA: out.append(get(i)); i = f[i]
        return b"".join(out)
    d = chain(dirs, fat, sec)
    E = [(d[k:k + 64][:max(struct.unpack_from("<H", d, k + 64)[0] - 2, 0)].decode("utf-16le"), *struct.unpack_from("<II", d, k + 116)) for k in range(0, len(d), 128)]
    _, s, z = next(e for e in E if e[0] in ("Workbook", "Book"))
    if z >= cut: return chain(s, fat, sec)[:z]
    mini = chain(E[0][1], fat, sec); x = chain(mf, fat, sec); mfat = struct.unpack(f"<{len(x) // 4}I", x)
    return chain(s, mfat, lambda i: mini[i * ms:(i + 1) * ms])[:z]


def rk(v):
    x = float(struct.unpack("<i", struct.pack("<I", v))[0] >> 2) if v & 2 else struct.unpack("<d", b"\0\0\0\0" + struct.pack("<I", v & 0xFFFFFFFC))[0]
    return x / 100 if v & 1 else x


def strings(p):
    """the shared strings, which may run over into CONTINUE records"""
    k, o, out = 0, 8, []
    for _ in range(struct.unpack_from("<I", p[0], 4)[0]):
        while o >= len(p[k]): o -= len(p[k]); k += 1
        c, f = struct.unpack_from("<HB", p[k], o); o += 3; r = e = 0
        if f & 8: r = struct.unpack_from("<H", p[k], o)[0]; o += 2
        if f & 4: e = struct.unpack_from("<I", p[k], o)[0]; o += 4
        s = ""
        while c:
            w = 2 if f & 1 else 1; m = min(c, (len(p[k]) - o) // w); s += p[k][o:o + m * w].decode("utf-16le" if w == 2 else "latin-1"); o += m * w; c -= m
            if c: k += 1; f = p[k][0]; o = 1
        o += 4 * r + e; out.append(s)
    return out


def rows(path):
    b = stream(open(path, "rb").read()); o = 0; S = []; cur = {}; part = None; sheet = 0; put = lambda r, c, v: cur.setdefault((sheet, r), {}).__setitem__(c, v)
    while o + 4 <= len(b):
        t, n = struct.unpack_from("<HH", b, o); x = b[o + 4:o + 4 + n]; o += 4 + n
        if t == 0xFC: part = [x]; continue
        if t == 0x3C and part is not None: part.append(x); continue
        if part is not None: S = strings(part); part = None
        if t == 0x809: sheet += 1
        elif t == 0xFD: r, c, _, i = struct.unpack("<HHHI", x); put(r, c, S[i])
        elif t == 0x203: r, c, _, v = struct.unpack("<HHHd", x); put(r, c, v)
        elif t == 0x27E: r, c, _, v = struct.unpack("<HHHI", x); put(r, c, rk(v))
        elif t == 0xBD:
            r, c = struct.unpack_from("<HH", x)
            for i in range((n - 6) // 6): put(r, c + i, rk(struct.unpack_from("<I", x, 6 + 6 * i)[0]))
        elif t == 0x204:
            r, c, _, m = struct.unpack_from("<HHHH", x); put(r, c, x[8:8 + m].decode("latin-1") if len(x) - 8 == m else x[9:].decode("utf-16le" if x[8] & 1 else "latin-1"))
    return [cur[k] for k in sorted(cur)]


if __name__ == "__main__":
    import sys
    for f in sys.argv[1:]:
        q = rows(f); assert q, f; print(f[-12:], len(q))
        for r in q[:9]: print("  ", {k: (v[:20] if isinstance(v, str) else v) for k, v in r.items()})
