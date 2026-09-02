"""Save/load the intermediate .npz format used within the data-prep
pipeline: a labeled/binary volume + its real-world voxel spacing (z, y, x).
This never reaches the app -- the pipeline's final output is a NIfTI file
(see nifti.py), which is what the app actually serves.
"""

import numpy as np


def save_volume(path, volume, spacing=(1.0, 1.0, 1.0)):
    np.savez_compressed(path, volume=volume, spacing=np.asarray(spacing, dtype=np.float64))


def load_volume(path):
    with np.load(path) as data:
        return data["volume"], tuple(data["spacing"].tolist())
