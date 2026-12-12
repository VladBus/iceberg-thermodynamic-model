"""Small independent checks for Stage 13 post-processing helpers."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "stage13_primary_matrix", ROOT / "python/analysis/stage13_primary_matrix.py"
)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("could not load Stage 13 analysis module")
ANALYSIS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ANALYSIS)


def main() -> int:
    checks = 0
    errors = 0

    depth_500_dbar = 500.0 * 1.0e4 / (1028.0 * 9.80665)
    tf = float(ANALYSIS.freezing_point(np.asarray([0.040]), np.asarray([depth_500_dbar]))[0])
    checks += 1
    if abs(tf - (-2.588567)) < 3.0e-3:
        print(f"PASS EOS-80 check value: {tf:.6f} °C")
    else:
        print(f"FAIL EOS-80 check value: got {tf:.6f} °C")
        errors += 1

    raw, melt_forcing = ANALYSIS.thermal_forcing_at_draft(
        np.asarray([-2.0, -1.0]),
        np.asarray([0.0, 0.0]),
        np.asarray([0.0, 0.0]),
    )
    checks += 1
    if np.array_equal(raw, np.asarray([-2.0, -1.0])) and np.array_equal(
        melt_forcing, np.asarray([0.0, 0.0])
    ):
        print("PASS nonnegative thermal-forcing convention")
    else:
        print(f"FAIL thermal-forcing convention: raw={raw}, clipped={melt_forcing}")
        errors += 1

    block = ANALYSIS.block_average(np.arange(64.0).reshape(4, 4, 4), target=2)
    checks += 1
    if block.shape == (2, 2, 2) and abs(block[0, 0, 0] - 10.5) < 1.0e-12:
        print("PASS voxel block-averaging for visualization")
    else:
        print(f"FAIL voxel block-averaging: shape={block.shape}, first={block[0, 0, 0]}")
        errors += 1

    shell = ANALYSIS.boundary_surface(np.ones((3, 3, 3), dtype=bool))
    checks += 1
    if int(np.count_nonzero(shell)) == 26 and not shell[1, 1, 1]:
        print("PASS six-neighbour voxel surface mask")
    else:
        print(f"FAIL voxel surface mask: count={np.count_nonzero(shell)}")
        errors += 1

    print(f"TOTAL CHECKS: {checks} ERRORS: {errors}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
