"""Synthetic slice-stack generation and shape-based interpolation.

Ported from nb.ipynb -- see that notebook for the derivation and the 2D
diagnostic plots (sagittal cuts, component counts) behind each of these.
"""

import numpy as np
from scipy.ndimage import distance_transform_edt, label


def make_sphere_slices(n_slices=10, size=128, radius=45, center=None):
    if center is None:
        center = (size // 2, size // 2)
    cy, cx = center
    yy, xx = np.mgrid[0:size, 0:size]
    dist2 = (yy - cy) ** 2 + (xx - cx) ** 2

    z = np.linspace(-1, 1, n_slices)
    slice_radius = radius * np.sqrt(np.clip(1 - z ** 2, 0, None))

    volume = np.zeros((n_slices, size, size), dtype=np.uint8)
    for i, r in enumerate(slice_radius):
        volume[i] = (dist2 <= r ** 2).astype(np.uint8)
    return volume


def make_branching_slices(n_slices=10, size=128, r_single=40, r_branch=22,
                           max_offset=32, branch_start=3, center=None):
    if center is None:
        center = (size // 2, size // 2)
    cy, cx = center
    yy, xx = np.mgrid[0:size, 0:size]

    span = max(1, n_slices - 1 - branch_start)
    t = np.clip((np.arange(n_slices) - branch_start) / span, 0, 1)
    radius = r_single + (r_branch - r_single) * t
    offset = max_offset * t

    volume = np.zeros((n_slices, size, size), dtype=np.uint8)
    for i in range(n_slices):
        r, o = radius[i], offset[i]
        dist_a = (yy - cy) ** 2 + (xx - (cx - o)) ** 2
        dist_b = (yy - cy) ** 2 + (xx - (cx + o)) ** 2
        volume[i] = ((dist_a <= r ** 2) | (dist_b <= r ** 2)).astype(np.uint8)
    return volume


def make_multi_structure_slices(n_slices=10, size=128,
                                 center_a=(64, 40), r_single=25, r_branch=13,
                                 max_offset_a=20, branch_start=2,
                                 center_b_x=98, r_b=14, bend_amp=12):
    yy, xx = np.mgrid[0:size, 0:size]
    cy_a, cx_a = center_a

    span = max(1, n_slices - 1 - branch_start)
    t_branch = np.clip((np.arange(n_slices) - branch_start) / span, 0, 1)
    radius_a = r_single + (r_branch - r_single) * t_branch
    offset_a = max_offset_a * t_branch

    t = np.linspace(0, 1, n_slices)
    cx_b = center_b_x + bend_amp * np.sin(np.pi * t)

    volume = np.zeros((n_slices, size, size), dtype=np.uint8)
    for i in range(n_slices):
        ra, oa = radius_a[i], offset_a[i]
        dist_a1 = (yy - cy_a) ** 2 + (xx - (cx_a - oa)) ** 2
        dist_a2 = (yy - cy_a) ** 2 + (xx - (cx_a + oa)) ** 2
        mask_a = (dist_a1 <= ra ** 2) | (dist_a2 <= ra ** 2)

        dist_b = (yy - cy_a) ** 2 + (xx - cx_b[i]) ** 2
        mask_b = dist_b <= r_b ** 2

        volume[i] = (mask_a | mask_b).astype(np.uint8)

    return volume


def interpolate_volume(volume, factor=10, kind="linear"):
    """Shape-based interpolation: interpolate each slice's signed distance
    field along z (not the raw 0/1 mask), then re-threshold at 0. Handles
    topology changes (a blob splitting into two) without any explicit
    object correspondence, since it operates per-voxel on a scalar field.
    """
    from scipy.interpolate import interp1d

    n = volume.shape[0]
    sdf = np.empty(volume.shape, dtype=np.float32)
    for i in range(n):
        mask = volume[i] > 0
        inside = distance_transform_edt(mask)
        outside = distance_transform_edt(~mask)
        sdf[i] = outside - inside

    z_orig = np.arange(n)
    z_new = np.linspace(0, n - 1, (n - 1) * factor + 1)
    sdf_interp = interp1d(z_orig, sdf, axis=0, kind=kind)(z_new)
    volume_interp = (sdf_interp <= 0).astype(np.uint8)
    return volume_interp


def count_components(volume):
    """Number of 3D connected components in a binary volume."""
    _, n_labels = label(volume)
    return n_labels


def downsample_volume(volume, factor):
    """Block-max downsample by `factor` along each axis -- for local preview
    on machines that can't fit label()/marching_cubes over the full volume
    in memory (e.g. a 91x5000x5000 scan is 2.3GB as uint8, but label()'s
    output alone is ~9GB as int32). Not a substitute for running the real
    pipeline at full resolution, e.g. on HPC.

    Uses max (not mean/nearest) so a thin structure that only fills part of
    a block still survives instead of being averaged/sampled away.
    """
    n, h, w = volume.shape
    n2, h2, w2 = n - n % factor, h - h % factor, w - w % factor
    trimmed = volume[:n2, :h2, :w2]
    blocks = trimmed.reshape(n2 // factor, factor, h2 // factor, factor, w2 // factor, factor)
    return blocks.max(axis=(1, 3, 5))
