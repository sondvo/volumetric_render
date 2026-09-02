"""Export the saved volume (data/volume.npz) as a NIfTI file -- the format
the backend app serves directly to Niivue.

Run from the data_prep/ directory: python build_nifti.py
"""

import os
from pathlib import Path

import nibabel as nib

from nifti import volume_to_nifti
from storage import load_volume
from volume import downsample_volume

# The browser has to decompress the whole file into one contiguous
# ArrayBuffer before it can render it -- a raw volume of more than a
# gigabyte or so risks "Array buffer allocation failed" regardless of how
# much RAM the machine producing it has.
# DOWNSAMPLE_FACTOR = int(os.environ.get("DOWNSAMPLE_FACTOR", "1"))
DOWNSAMPLE_FACTOR = 4

# Visualization-only z exaggeration, same idea as Z_VIZ_SCALE in nb.ipynb.
# This data's true spacing (e.g. dz=0.1 vs dx=dy=1.0) makes the physical
# extent something like x=5000, y=5000, z=9 -- ~550x wider than deep, so a
# true-to-scale render is indistinguishable from a flat sheet. Stretched
# here (metadata only -- volume.npz itself is untouched).
Z_STRETCH = float(os.environ.get("Z_STRETCH", "50"))

VOLUME_PATH = Path(__file__).resolve().parent / "data" / "volume.npz"
NIFTI_PATH = Path(__file__).resolve().parent.parent / "backend" / "data" / "volume.nii.gz"

if __name__ == "__main__":
    volume, spacing = load_volume(VOLUME_PATH)

    if DOWNSAMPLE_FACTOR > 1:
        print(f"downsampling by {DOWNSAMPLE_FACTOR}x per axis: {volume.shape} -> ", end="")
        volume = downsample_volume(volume, DOWNSAMPLE_FACTOR)
        spacing = tuple(s * DOWNSAMPLE_FACTOR for s in spacing)
        print(volume.shape)

    render_spacing = (spacing[0] * Z_STRETCH, spacing[1], spacing[2])

    img = volume_to_nifti(volume, render_spacing)
    NIFTI_PATH.parent.mkdir(exist_ok=True)
    nib.save(img, NIFTI_PATH)
    extent = tuple(round(dim * sp, 1) for dim, sp in zip(volume.shape, render_spacing))
    print(f"saved {volume.shape} volume ({volume.nbytes / 1e6:.1f} MB raw, "
          f"spacing={render_spacing}, extent(z,y,x)={extent}) to {NIFTI_PATH}")
