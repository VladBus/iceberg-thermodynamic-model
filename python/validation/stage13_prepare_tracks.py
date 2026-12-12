#!/usr/bin/env python3
"""Export Stage 12.20 trajectories for Stage 13 fixed-track sensitivity runs.

The Stage 12.20 force CSV timestamps label the pre-step time while position and
ice velocity are written after the step. This exporter shifts those records by
one model timestep and prepends the documented initial position with zero
initial velocity. The resulting five-column CSV is consumed by the optional
velocity-aware ``--prescribed_trajectory`` path in ``app/iceberg_run.f90``.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STAGE12_RUNS = ROOT / "data/validation/stage12.20/final"
DEFAULT_OUTPUT = ROOT / "data/validation/stage13/tracks"

CASES = {
    "FJL_A_2020": (2020, 80.5, 45.0),
    "NZ_A_2020": (2020, 75.0, 53.583),
    "NZ_B_2020": (2020, 78.0, 55.0),
    "FJL_A_2024": (2024, 80.5, 45.0),
    "NZ_A_2024": (2024, 75.0, 53.583),
    "NZ_B_2024": (2024, 78.0, 55.0),
}
FIELDS = ("time_s", "lat", "lon", "u_ice_m_s", "v_ice_m_s")
OUTPUT_FIELDS = ("time_s", "lat", "lon", "u_ice_m_s", "v_ice_m_s")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def describe_path(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path.resolve())


def export_track(
    forces_csv: Path,
    output_csv: Path,
    start_lat: float,
    start_lon: float,
    duration_seconds: int,
    dt_seconds: int,
) -> dict:
    """Write a time-aligned five-column prescribed track and return provenance."""
    if dt_seconds <= 0 or duration_seconds <= 0:
        raise ValueError("duration_seconds and dt_seconds must be positive")
    if duration_seconds % dt_seconds != 0:
        raise ValueError("duration_seconds must be an integer multiple of dt_seconds")
    if not math.isfinite(start_lat) or not math.isfinite(start_lon):
        raise ValueError("initial latitude/longitude must be finite")
    if output_csv.exists():
        raise FileExistsError(f"refusing to overwrite existing trajectory: {output_csv}")

    nsteps = duration_seconds // dt_seconds
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    expected_source_time = 0

    with forces_csv.open("r", newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)
        missing = [field for field in FIELDS if field not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{forces_csv}: missing columns {missing}")

        with output_csv.open("w", newline="", encoding="utf-8") as target:
            writer = csv.DictWriter(target, fieldnames=OUTPUT_FIELDS)
            writer.writeheader()
            writer.writerow(
                {
                    "time_s": 0,
                    "lat": f"{start_lat:.10f}",
                    "lon": f"{start_lon:.10f}",
                    "u_ice_m_s": 0,
                    "v_ice_m_s": 0,
                }
            )

            for row in reader:
                try:
                    source_time = float(row["time_s"])
                    lat = float(row["lat"])
                    lon = float(row["lon"])
                    u_ice = float(row["u_ice_m_s"])
                    v_ice = float(row["v_ice_m_s"])
                except (TypeError, ValueError) as exc:
                    raise ValueError(f"{forces_csv}: invalid numeric row {written + 2}") from exc

                if source_time >= duration_seconds:
                    break
                values = (source_time, lat, lon, u_ice, v_ice)
                if not all(math.isfinite(value) for value in values):
                    raise ValueError(f"{forces_csv}: non-finite value in row {written + 2}")
                if abs(source_time - expected_source_time) > 1.0e-6:
                    raise ValueError(
                        f"{forces_csv}: expected source time {expected_source_time}, "
                        f"found {source_time}"
                    )

                writer.writerow(
                    {
                        "time_s": f"{source_time + dt_seconds:.1f}",
                        "lat": row["lat"].strip(),
                        "lon": row["lon"].strip(),
                        "u_ice_m_s": row["u_ice_m_s"].strip(),
                        "v_ice_m_s": row["v_ice_m_s"].strip(),
                    }
                )
                written += 1
                expected_source_time += dt_seconds

    if written != nsteps:
        output_csv.unlink(missing_ok=True)
        raise ValueError(
            f"{forces_csv}: only {written}/{nsteps} source steps cover the requested duration"
        )

    return {
        "input": describe_path(forces_csv),
        "input_sha256": sha256_file(forces_csv),
        "output": describe_path(output_csv),
        "output_sha256": sha256_file(output_csv),
        "duration_seconds": duration_seconds,
        "dt_seconds": dt_seconds,
        "records": written + 1,
        "initial_lat_lon": [start_lat, start_lon],
        "initial_u_v_m_s": [0.0, 0.0],
        "time_alignment": "saved post-step state at source_time maps to trajectory time source_time + dt",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--dt", type=int, default=3600)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--case", action="append", choices=tuple(CASES), default=[])
    args = parser.parse_args()

    selected = args.case or list(CASES)
    duration_seconds = args.days * 86400
    args.output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "stage": "13",
        "kind": "fixed-track export",
        "duration_days": args.days,
        "dt_seconds": args.dt,
        "cases": {},
    }

    for case in selected:
        _, start_lat, start_lon = CASES[case]
        forces_csv = STAGE12_RUNS / case / "run.nc_forces.csv"
        if not forces_csv.is_file():
            raise SystemExit(f"missing Stage 12.20 force diagnostics: {forces_csv}")
        output_csv = args.output_dir / f"{case}_{args.days}d_uvw.csv"
        manifest["cases"][case] = export_track(
            forces_csv,
            output_csv,
            start_lat,
            start_lon,
            duration_seconds,
            args.dt,
        )
        print(f"EXPORTED {case}: {manifest['cases'][case]['records']} records")

    manifest_path = args.output_dir / "trajectory_manifest.json"
    if manifest_path.exists():
        raise SystemExit(f"refusing to overwrite existing manifest: {manifest_path}")
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"MANIFEST {manifest_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
