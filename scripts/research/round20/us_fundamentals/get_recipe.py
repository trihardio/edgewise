"""The statement source's tag list (concepts.py, Apache licence), saved as text for live_facts.py, which parses it and never runs it."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from net import get
get("https://huggingface.co/datasets/ZipLime/company-fundamentals/raw/main/recipe/concepts.py", Path(__file__).parent / "data/recipe/recipe__concepts.py.txt")
