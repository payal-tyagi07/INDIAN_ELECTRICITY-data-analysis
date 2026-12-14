"""Pulls the 37 figures out of the executed notebook into frontend/img/ and writes frontend/data/notebook.json.
Usage: python pipeline/extract_notebook_outputs.py"""
import base64, json
from pathlib import Path
from notebook_results import T

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "frontend" / "img"; IMG.mkdir(parents=True, exist_ok=True)
nb = json.loads((ROOT / "notebooks" / "Electricity_Demand_Project.ipynb").read_text())
n = 0
for i, c in enumerate(nb["cells"]):
    k = 0
    for o in c.get("outputs", []):
        png = o.get("data", {}).get("image/png")
        if png:
            (IMG / f"c{i}_{k}.png").write_bytes(base64.b64decode(png)); k += 1; n += 1
(ROOT / "frontend" / "data" / "notebook.json").write_text(json.dumps(T, separators=(",", ":")))
print(f"{n} figures -> {IMG}; tables -> notebook.json")
