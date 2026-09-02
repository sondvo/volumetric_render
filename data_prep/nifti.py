"""Convert our (volume, spacing) format to NIfTI, the format Niivue (and the
backend app) consumes directly.
"""

import nibabel as nib
import numpy as np


def volume_to_nifti(volume, spacing):
    # volume axes are (z, y, x); NIfTI expects (x, y, z).
    data = np.asarray(volume).transpose(2, 1, 0)
    dz, dy, dx = spacing
    affine = np.diag([dx, dy, dz, 1.0])
    return nib.Nifti1Image(data, affine)
