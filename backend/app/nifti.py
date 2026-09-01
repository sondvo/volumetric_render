"""Convert our (volume, spacing) format to NIfTI, the format Niivue loads
directly -- it raycasts the voxel data on the GPU, so no mesh extraction is
needed at all for the frontend to render it.
"""

import nibabel as nib
import numpy as np


def volume_to_nifti(volume, spacing):
    # volume axes are (z, y, x); NIfTI expects (x, y, z).
    data = np.asarray(volume).transpose(2, 1, 0)
    dz, dy, dx = spacing
    affine = np.diag([dx, dy, dz, 1.0])
    return nib.Nifti1Image(data, affine)
