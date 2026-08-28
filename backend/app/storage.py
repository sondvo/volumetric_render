"""Save/load the backend's input format: a labeled/binary volume + its
real-world voxel spacing (z, y, x). This is the only thing the API server
depends on -- it never generates or interpolates data itself.
"""

import numpy as np


def save_volume(path, volume, spacing=(1.0, 1.0, 1.0)):
    np.savez_compressed(path, volume=volume, spacing=np.asarray(spacing, dtype=np.float64))


def load_volume(path):
    with np.load(path) as data:
        return data["volume"], tuple(data["spacing"].tolist())
