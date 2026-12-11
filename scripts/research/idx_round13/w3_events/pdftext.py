"""Minimal text pull from simple PDFs (MSCI public lists, Apache FOP, base-14 fonts): inflate every FlateDecode stream
and read the literal strings of Tj / TJ operators, one line per BT..ET block. No dependency.
shortcut: no ToUnicode/CID decoding; a PDF with embedded subset fonts returns junk, use a real parser then."""
import re
import sys
import zlib


def streams(raw: bytes):
    for m in re.finditer(rb"stream\r?\n", raw):
        end = raw.find(b"endstream", m.end())
        try:
            yield zlib.decompress(raw[m.end():end])
        except zlib.error:
            continue


def _lit(s: bytes) -> str:
    s = re.sub(rb"\\([nrtbf()\\])", lambda x: {b"n": b"\n", b"r": b"", b"t": b" ", b"b": b"", b"f": b""}.get(x.group(1), x.group(1)), s)
    s = re.sub(rb"\\([0-7]{1,3})", lambda x: bytes([int(x.group(1), 8) & 255]), s)
    return s.decode("latin-1")


def text(raw: bytes) -> list[str]:
    """One line per TJ array or Tj string, in stream order (BT/ET are not used: 'ET' occurs inside names)."""
    out = []
    pat = re.compile(rb"\[((?:\((?:\\.|[^\\)])*\)|[^\]\(])*)\]\s*TJ|\(((?:\\.|[^\\)])*)\)\s*Tj", re.S)
    for st in streams(raw):
        for m in pat.finditer(st):
            body = m.group(1) if m.group(1) is not None else b"(" + m.group(2) + b")"
            line = "".join(_lit(p) for p in re.findall(rb"\(((?:\\.|[^\\)])*)\)", body))
            if line.strip():
                out.append(line)
    return out


if __name__ == "__main__":
    for ln in text(open(sys.argv[1], "rb").read()):
        print(ln)
