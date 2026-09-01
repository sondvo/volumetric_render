"""Run marching_cubes/labeling once, offline, and save the result -- this is
the slow step (minutes+ on a large volume) and should never happen inside
the API server. Run this wherever the compute lives (HPC for a large
volume), then copy data/mesh.npz next to the server; app/main.py only loads
the finished mesh.

Run from the backend/ directory: python scripts/build_mesh.py
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.mesh import volume_to_meshes
from app.storage import load_volume, save_meshes
from app.volume import downsample_volume

Z_VIZ_SCALE = 10  # visualization-only z exaggeration -- keep in sync with app/main.py

# Local-preview only: label()/marching_cubes over a full-resolution volume
# can easily exceed available RAM (e.g. label()'s output alone is ~4x the
# volume's size). Set e.g. DOWNSAMPLE_FACTOR=4 to shrink it before meshing.
# Leave at 1 (full resolution) when running on a machine that can fit it --
# HPC, most likely, for anything scan-sized.
DOWNSAMPLE_FACTOR = int(os.environ.get("DOWNSAMPLE_FACTOR", "1"))

VOLUME_PATH = Path(__file__).resolve().parent.parent / "data" / "volume.npz"
MESH_PATH = Path(__file__).resolve().parent.parent / "data" / "mesh.npz"

if __name__ == "__main__":
    volume, spacing = load_volume(VOLUME_PATH)

    if DOWNSAMPLE_FACTOR > 1:
        print(f"downsampling by {DOWNSAMPLE_FACTOR}x per axis: {volume.shape} -> ", end="")
        volume = downsample_volume(volume, DOWNSAMPLE_FACTOR)
        spacing = tuple(s * DOWNSAMPLE_FACTOR for s in spacing)
        print(volume.shape)

    render_spacing = (spacing[0] * Z_VIZ_SCALE, spacing[1], spacing[2])

    structures = volume_to_meshes(volume, spacing=render_spacing)

    save_meshes(MESH_PATH, structures)
    n_verts = sum(len(s["vertices"]) // 3 for s in structures)
    print(f"saved {len(structures)} structure(s), {n_verts} total vertices, to {MESH_PATH}")
