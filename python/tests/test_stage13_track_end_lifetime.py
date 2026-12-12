#!/usr/bin/env python3
"""Unit checks for Stage 13 lifetime-threshold interpolation/censoring."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python" / "analysis"))

from stage13_track_end_lifetime import threshold_crossing_days  # noqa: E402


def main() -> int:
    checks = 0
    errors = 0

    crossing = threshold_crossing_days(
        np.asarray([0.0, 1.0, 2.0]),
        np.asarray([100.0, 80.0, 40.0]),
        0.50,
    )
    checks += 1
    if crossing is not None and abs(crossing - 1.75) < 1.0e-12:
        print("PASS linearly interpolated t50")
    else:
        errors += 1
        print(f"FAIL linearly interpolated t50: {crossing}")

    exact = threshold_crossing_days(
        np.asarray([0.0, 1.0, 2.0]),
        np.asarray([100.0, 50.0, 0.0]),
        0.50,
    )
    checks += 1
    if exact == 1.0:
        print("PASS exact threshold time")
    else:
        errors += 1
        print(f"FAIL exact threshold time: {exact}")

    censored = threshold_crossing_days(
        np.asarray([0.0, 1.0, 2.0]),
        np.asarray([100.0, 80.0, 60.0]),
        0.50,
    )
    checks += 1
    if censored is None:
        print("PASS unreached threshold remains censored")
    else:
        errors += 1
        print(f"FAIL unreached threshold returned {censored}")

    print(f"TOTAL CHECKS: {checks} ERRORS: {errors}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
