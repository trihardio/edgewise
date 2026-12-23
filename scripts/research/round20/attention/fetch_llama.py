from importlib.machinery import SourceFileLoader
from pathlib import Path
ME = Path(__file__).parent; print(SourceFileLoader("r20net", str(ME.parent / "net.py")).load_module().get("https://api.llama.fi/protocols", ME / "data/llama.json", timeout=120))
