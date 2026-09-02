from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

app = FastAPI(title="Volumetric Render API")

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://localhost:\d+",  # Vite picks a free port each run
    allow_methods=["GET"],
    allow_headers=["*"],
)

# Serves whatever NIfTI file(s) are in data/ -- e.g. GET /data/volume.nii.gz.
# Resolved per request, not checked/loaded at startup (check_dir=False: the
# app has no opinion about what data exists, or whether data/ even exists
# yet, until a request actually asks for a file).
app.mount("/data", StaticFiles(directory=DATA_DIR, check_dir=False), name="data")
