"""Numbers out of an old .xls (OLE2 + BIFF8) with the standard library: {sheet: {(row, col): value}}. No Excel reader is installed here."""
import struct
def stream(b, want=("Workbook", "Book")):
    ss = 1 << struct.unpack_from("<H", b, 30)[0]; sec = lambda i: b[(i + 1) * ss:(i + 2) * ss]
    dif = [x for x in struct.unpack_from("<109I", b, 76) if x < 0xFFFFFFFA]; nx = struct.unpack_from("<I", b, 68)[0]
    while nx < 0xFFFFFFFA: q = struct.unpack(f"<{ss // 4}I", sec(nx)); dif += [x for x in q[:-1] if x < 0xFFFFFFFA]; nx = q[-1]
    fat = [y for s in dif for y in struct.unpack(f"<{ss // 4}I", sec(s))]
    def chain(i):
        o = []
        while i < 0xFFFFFFFA: o.append(sec(i)); i = fat[i]
        return b"".join(o)
    d = chain(struct.unpack_from("<I", b, 48)[0])
    for k in range(0, len(d), 128):
        n = struct.unpack_from("<H", d, k + 64)[0]
        if d[k:k + max(n - 2, 0)].decode("utf-16le", "ignore") in want: return chain(struct.unpack_from("<I", d, k + 116)[0])[:struct.unpack_from("<I", d, k + 120)[0]]
def rk(v):
    x = float(struct.unpack("<i", struct.pack("<I", v))[0] >> 2) if v & 2 else struct.unpack("<d", b"\0" * 4 + struct.pack("<I", v & 0xFFFFFFFC))[0]; return x / 100 if v & 1 else x
def read(path):
    w = stream(open(path, "rb").read()); p, sh, out, cur = 0, [], {}, None
    while p + 4 <= len(w):
        t, n = struct.unpack_from("<HH", w, p); r = w[p + 4:p + 4 + n]
        if t == 0x85: a = struct.unpack_from("<I", r)[0]; ln, fl = r[6], r[7]; sh.append((a, r[8:8 + ln * (1 + (fl & 1))].decode("utf-16le" if fl & 1 else "latin1")))
        if t == 0x809: cur = out.setdefault(dict(sh).get(p, "globals"), {})
        if t == 0x203: y, x, _, v = struct.unpack_from("<HHHd", r); cur[y, x] = v
        if t == 0x27E: y, x, _, v = struct.unpack_from("<HHHI", r); cur[y, x] = rk(v)
        if t == 0xBD:
            y, x = struct.unpack_from("<HH", r)
            for i in range((n - 6) // 6): cur[y, x + i] = rk(struct.unpack_from("<I", r, 6 + 6 * i)[0])
        p += 4 + n
    return out
