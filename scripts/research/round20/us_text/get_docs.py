"""Structure of every 10-K and 10-Q (headings, blocks, byte offsets; no text): edgar-itemize 1.0.0, Malcolm Wardlaw, CC-BY 4.0, public copy on Hugging Face -> data/docs/"""
import sys
from pathlib import Path
H = Path(__file__).parent; sys.path.insert(0, str(H.parent)); from net import get
for f in ("documents-10k", "documents-10q"): print(get(f"https://huggingface.co/datasets/Zenodo-ML/edgar-itemize-1.0.0-Form-10-K-10-Q-Byte-Offsets-Headings/resolve/main/{f}.parquet", H / f"data/docs/{f}.parquet", tries=9), flush=True)
