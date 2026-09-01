"""Save/load the backend's on-disk formats:

- volume: a labeled/binary volume + its real-world voxel spacing (z, y, x).
- meshes: the precomputed per-structure surfaces (marching_cubes output).
  main.py only ever loads meshes -- it never runs marching_cubes/label
  itself, since that's the slow step and shouldn't happen on every server
  restart. Run scripts/build_mesh.py once (on HPC for large volumes) to
  produce it.
"""

import numpy as np


def save_volume(path, volume, spacing=(1.0, 1.0, 1.0)):
    np.savez_compressed(path, volume=volume, spacing=np.asarray(spacing, dtype=np.float64))


def load_volume(path):
    with np.load(path) as data:
        return data["volume"], tuple(data["spacing"].tolist())


def save_meshes(path, structures):
    arrays = {
        "ids": np.asarray([s["id"] for s in structures], dtype=np.int32),
        "colors": np.asarray([s["color"] for s in structures]),
    }
    for i, s in enumerate(structures):
        arrays[f"vertices_{i}"] = np.asarray(s["vertices"], dtype=np.float32)
        arrays[f"faces_{i}"] = np.asarray(s["faces"], dtype=np.int32)
    np.savez_compressed(path, **arrays)


def load_meshes(path):
    with np.load(path) as data:
        ids, colors = data["ids"], data["colors"]
        return [
            {
                "id": int(ids[i]),
                "color": str(colors[i]),
                "vertices": data[f"vertices_{i}"].tolist(),
                "faces": data[f"faces_{i}"].tolist(),
            }
            for i in range(len(ids))
        ]
