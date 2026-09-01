"""Example of the workflow for preparing data for the visualizer: derive a
binary volume from your slices, interpolate it, then save it in the format
app/main.py expects. make_branching_slices/interpolate_volume are just
example/helper functions -- swap them for however you load and interpolate
your own slice stack, as long as you end up with a binary/labeled 3D array
and its (z, y, x) spacing to hand to save_volume.

Run from the backend/ directory: python scripts/build_example_volume.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.storage import save_volume
from app.volume import interpolate_volume, make_branching_slices  # single structure, temporarily -- swap back to make_multi_structure_slices for the multi-structure case

FACTOR = 10
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "volume.npz"

if __name__ == "__main__":
    volume = make_branching_slices()
    volume_interp = interpolate_volume(volume, factor=FACTOR)

    # True voxel spacing: interpolation makes z FACTOR times denser, x/y are
    # untouched. (Any Z_VIZ_SCALE-style exaggeration is a rendering choice,
    # applied later in main.py -- not baked into the saved data.)
    spacing = (1 / FACTOR, 1.0, 1.0)

    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    save_volume(OUTPUT_PATH, volume_interp, spacing=spacing)
    print(f"saved volume {volume_interp.shape} (spacing={spacing}) to {OUTPUT_PATH}")
