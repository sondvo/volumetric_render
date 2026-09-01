from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

app = FastAPI(title="Volumetric Render API")

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://localhost:\d+",  # Vite picks a free port each run
    allow_methods=["GET"],
    allow_headers=["*"],
)

NIFTI_PATH = Path(__file__).resolve().parent.parent / "data" / "volume.nii.gz"

if not NIFTI_PATH.exists():
    raise FileNotFoundError(
        f"{NIFTI_PATH} not found. Prepare it first, e.g.:\n"
        f"  python scripts/build_example_volume.py && python scripts/build_nifti.py"
    )


@app.get("/api/volume.nii.gz")
def get_volume():
    return FileResponse(NIFTI_PATH, media_type="application/gzip")
