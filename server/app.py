"""Optional FastAPI server: serves the dashboard and its JSON as /api/<name>.
Run:  uvicorn server.app:app --reload      (from the project root)
The dashboard also works without this server: python -m http.server -d frontend 8000"""
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parents[1]
FRONTEND, DATA = ROOT / "frontend", ROOT / "frontend" / "data"
NAMES = {"overview", "demand", "states", "scada", "pca", "models"}

app = FastAPI(title="India Grid Intelligence", version="1.0.0")

@app.get("/api/health")
def health():
    return {"status": "ok", "datasets": sorted(p.stem for p in DATA.glob("*.json"))}

@app.get("/api/{name}")
def dataset(name: str):
    if name not in NAMES or not (DATA / f"{name}.json").exists():
        raise HTTPException(404, f"unknown dataset '{name}'. Run pipeline/build_dashboard_data.py first.")
    return FileResponse(DATA / f"{name}.json", media_type="application/json")

app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")
