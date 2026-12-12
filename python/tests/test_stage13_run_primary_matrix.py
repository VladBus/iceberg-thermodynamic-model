#!/usr/bin/env python3
"""Checks for exact per-case track-end duration handling in the Stage 13 runner."""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python" / "validation"))

from stage13_run_primary_matrix import (  # noqa: E402
    compare_calved_events,
    exact_steps_from_duration,
    float32_scale_tolerance,
    fortran_days_argument,
    threshold_time_seconds,
)


def main() -> int:
    checks = 0
    errors = 0

    durations_hours = (7771, 1514, 3863, 2821, 4730, 1195)
    for hours in durations_hours:
        seconds = hours * 3600
        steps = exact_steps_from_duration(seconds, 3600)
        days_argument = fortran_days_argument(seconds, 3600)
        allocated_steps = int(float(days_argument) * 86400.0 / 3600.0)
        checks += 1
        if steps == hours and allocated_steps == hours:
            print(f"PASS exact hourly track end: {hours} steps")
        else:
            errors += 1
            print(
                f"FAIL exact hourly track end: expected {hours}, "
                f"got steps={steps}, Fortran days arg={allocated_steps}"
            )

    checks += 1
    try:
        exact_steps_from_duration(3601.0, 3600)
    except ValueError:
        print("PASS non-aligned track endpoint is rejected")
    else:
        errors += 1
        print("FAIL non-aligned track endpoint should be rejected")

    crossing = threshold_time_seconds([0.0, 3600.0, 7200.0], [100.0, 80.0, 40.0], 0.5)
    checks += 1
    if crossing is not None and abs(crossing - 6300.0) < 1.0e-9:
        print("PASS interpolated threshold time")
    else:
        errors += 1
        print(f"FAIL interpolated threshold time: {crossing}")

    checks += 1
    if threshold_time_seconds([0.0, 3600.0, 7200.0], [100.0, 90.0, 80.0], 0.5) is None:
        print("PASS unreached threshold remains censored")
    else:
        errors += 1
        print("FAIL unreached threshold should be censored")

    limit = float32_scale_tolerance([418051136.0], 0.05, 2.0)[0]
    checks += 1
    if abs(limit - 64.0) < 1.0e-12:
        print("PASS scale-aware float32 mass tolerance")
    else:
        errors += 1
        print(f"FAIL scale-aware float32 mass tolerance: {limit}")

    with tempfile.TemporaryDirectory(prefix="stage13_calved_", dir="/tmp/opencode") as tmp:
        root = Path(tmp)
        reference = root / "reference.run.nc"
        candidate = root / "candidate.run.nc"
        (root / "reference.run.nc_calved.csv").write_text(
            "time_s,mass_kg,energy_J,size_x_m,size_y_m,size_z_m,cells\n"
            "3600.0,1000.0,1.0e9,6.0,6.0,1.0,10\n",
            encoding="utf-8",
        )
        (root / "candidate.run.nc_calved.csv").write_text(
            "time_s,mass_kg,energy_J,size_x_m,size_y_m,size_z_m,cells\n"
            "3600.0,1000.02,1.0e9,6.0,6.0,1.0,10\n",
            encoding="utf-8",
        )
        comparison = compare_calved_events(reference, candidate)
        checks += 1
        if comparison["passed"] and abs(comparison["max_event_mass_diff_kg"] - 0.02) < 1.0e-9:
            print("PASS calved events accept bounded mass difference")
        else:
            errors += 1
            print(f"FAIL calved event comparison: {comparison}")

        (root / "candidate.run.nc_calved.csv").write_text(
            "time_s,mass_kg,energy_J,size_x_m,size_y_m,size_z_m,cells\n"
            "7200.0,1000.02,1.0e9,6.0,6.0,1.0,10\n",
            encoding="utf-8",
        )
        comparison = compare_calved_events(reference, candidate)
        checks += 1
        if not comparison["passed"]:
            print("PASS calved-event time mismatch is rejected")
        else:
            errors += 1
            print("FAIL calved-event time mismatch should be rejected")

    print(f"TOTAL CHECKS: {checks} ERRORS: {errors}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
