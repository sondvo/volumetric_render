"""Export the saved volume (data/volume.npz) as a NIfTI file for Niivue to
load directly.

Run from the backend/ directory: python scripts/build_nifti.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import nibabel as nib

from app.nifti import volume_to_nifti
from app.storage import load_volume

VOLUME_PATH = Path(__file__).resolve().parent.parent / "data" / "volume.npz"
NIFTI_PATH = Path(__file__).resolve().parent.parent / "data" / "volume.nii.gz"

if __name__ == "__main__":
    volume, spacing = load_volume(VOLUME_PATH)
    img = volume_to_nifti(volume, spacing)
    nib.save(img, NIFTI_PATH)
    print(f"saved {volume.shape} volume (spacing={spacing}) to {NIFTI_PATH}")
