"""Print module docstring, constants, and function signatures + docstring first lines for given files (scout helper)."""
import ast
import sys

for path in sys.argv[1:]:
    src = open(path).read()
    t = ast.parse(src)
    print(f"#### {path}")
    d = ast.get_docstring(t)
    if d:
        print("DOC:", d[:int(1200)].replace("\n", " | "))
    for n in t.body:
        if isinstance(n, ast.Assign) and len(src.splitlines()[n.lineno - 1]) < 150:
            print(f"L{n.lineno} CONST:", src.splitlines()[n.lineno - 1].strip())
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            seg = ast.get_source_segment(src, n) or ""
            if isinstance(n, ast.FunctionDef):
                sig = seg.split("\n")[0]
                # multi-line signature: join until ':' at end
                lines = seg.split("\n")
                s = lines[0]
                i = 1
                while not s.rstrip().endswith(":") and i < len(lines):
                    s += " " + lines[i].strip()
                    i += 1
            else:
                s = f"class {n.name}"
            doc = ast.get_docstring(n) or ""
            print(f"L{n.lineno} {s.strip()}")
            if doc:
                print("    DOC:", doc[:500].replace("\n", " | "))
