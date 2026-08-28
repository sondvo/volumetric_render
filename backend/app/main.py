from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .mesh import volume_to_meshes
from .storage import load_volume

app = FastAPI(title="Volumetric Render API")

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://localhost:\d+",  # Vite picks a free port each run
    allow_methods=["GET"],
    allow_headers=["*"],
)

VOLUME_PATH = Path(__file__).resolve().parent.parent / "data" / "volume.npz"
Z_VIZ_SCALE = 10  # visualization-only z exaggeration, applied on top of the saved spacing

if not VOLUME_PATH.exists():
    raise FileNotFoundError(
        f"{VOLUME_PATH} not found. Prepare it first, e.g.:\n"
        f"  python scripts/build_example_volume.py"
    )
volume, spacing = load_volume(VOLUME_PATH)
render_spacing = (spacing[0] * Z_VIZ_SCALE, spacing[1], spacing[2])
structures = volume_to_meshes(volume, spacing=render_spacing)


@app.get("/api/mesh")
def get_mesh():
    return {"structures": structures}
