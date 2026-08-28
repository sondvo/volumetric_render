"""Turn a binary volume into per-structure surface meshes for the frontend."""

import numpy as np
from scipy.ndimage import label
from skimage.measure import marching_cubes

PALETTE = ["#4682B4", "#3CB371", "#FF6347", "#FFA500", "#9370DB", "#20B2AA"]


def volume_to_meshes(volume, spacing=(1.0, 1.0, 1.0)):
    """Label the volume's 3D connected components and run marching cubes on
    each separately, so unrelated structures come back as distinct meshes
    (a branching trunk stays one mesh; a disconnected tube is another).

    spacing is (z, y, x), matching the volume's axis order.
    """
    labeled, n_labels = label(volume)

    structures = []
    for lbl in range(1, n_labels + 1):
        comp = labeled == lbl
        verts, faces, _, _ = marching_cubes(comp.astype(np.float32), level=0.5, spacing=spacing)
        verts_xyz = verts[:, [2, 1, 0]]  # (z, y, x) -> (x, y, z)

        structures.append({
            "id": lbl,
            "color": PALETTE[(lbl - 1) % len(PALETTE)],
            "vertices": verts_xyz.astype(np.float32).flatten().tolist(),
            "faces": faces.astype(np.int32).flatten().tolist(),
        })

    return structures
