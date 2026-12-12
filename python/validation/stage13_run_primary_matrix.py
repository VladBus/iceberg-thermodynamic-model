#!/usr/bin/env python3
"""Run the Stage 13 prescribed-track ocean-temperature sensitivity matrix.

Runs are strictly sequential. Zero-offset prescribed-track controls must match
the Stage 12.20 outputs before any nonzero-temperature scenario is launched.
The duration may be a fixed integer number of days or the exact final hourly
timestamp of each Stage 12.20 track. This script does not download data and
refuses to overwrite an existing batch.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import xarray as xr

from stage13_prepare_tracks import CASES, export_track

ROOT = Path(__file__).resolve().parents[2]
STAGE12_RUNS = ROOT / "data/validation/stage12.20/final"
GLORYS_ROOT = ROOT / "data/input/reanalysis/glorys"
ERA5_ROOT = ROOT / "data/input/reanalysis/era5"
GRID_FILE = ROOT / "data/input/processed/grid/grid.nc"
STATIC_FILE = ROOT / "data/input/static/glorys_static_barents.nc"
DEFAULT_OFFSETS = (0.0, -0.05, 0.05, -0.10, 0.10)
CONTROL_EXACT_VARIABLES = (
    "time",
    "mass",
    "draft",
    "ocean_T_draft",
    "ocean_S_draft",
    "mass_loss_lateral",
    "mass_loss_surface",
    "mass_loss_vapor",
    "mass_loss_wave",
)
BASAL_LOSS_TOL_KG = 0.02
LONG_HORIZON_TOLERANCES = {
    "mass_floor_kg": 0.05,
    "mass_float32_spacings": 2.0,
    "draft_floor_m": 1.0e-6,
    "draft_float32_spacings": 2.0,
    "ocean_T_draft": 5.0e-5,
    "ocean_S_draft": 1.0e-8,
    "component_cumulative_relative": 1.0e-6,
    "component_cumulative_floor_kg": 0.05,
    "calved_mass_floor_kg": 0.05,
    "calved_mass_float32_spacings": 2.0,
    "threshold_seconds": 3600,
    "terminal_grounding_mass_relative": 1.0e-3,
    "terminal_grounding_draft_relative": 1.0e-3,
    "terminal_grounding_component_relative": 1.0e-3,
}
VALID_COMPLETION_STATUSES = {"COMPLETE", "MELTED_OUT", "STOPPED_FORCING"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def offset_tag(delta_t: float) -> str:
    if abs(delta_t) < 1.0e-12:
        return "dT_0p00"
    sign = "m" if delta_t < 0.0 else "p"
    return f"dT_{sign}{abs(delta_t):.2f}".replace(".", "p")


def find_binary(explicit: Path | None) -> Path:
    if explicit is not None:
        binary = explicit if explicit.is_absolute() else ROOT / explicit
        if binary.is_file():
            return binary.resolve()
        raise SystemExit(f"iceberg_run not found: {binary}")
    candidates = list((ROOT / "build").glob("*/app/iceberg_run"))
    if candidates:
        return max(candidates, key=lambda path: path.stat().st_mtime).resolve()
    found = shutil.which("iceberg_run")
    if found:
        return Path(found).resolve()
    raise SystemExit("iceberg_run not found; build it with the repository command")


def parse_offsets(value: str) -> tuple[float, ...]:
    try:
        offsets = tuple(float(part.strip()) for part in value.split(",") if part.strip())
    except ValueError as exc:
        raise argparse.ArgumentTypeError("offsets must be comma-separated numbers") from exc
    if not offsets or len(set(offsets)) != len(offsets):
        raise argparse.ArgumentTypeError("offsets must be nonempty and unique")
    if not any(abs(offset) < 1.0e-12 for offset in offsets):
        raise argparse.ArgumentTypeError("offsets must include the zero control")
    return offsets


def exact_steps_from_duration(duration_seconds: float, dt_seconds: int) -> int:
    """Return an exact step count or reject a non-aligned duration."""
    if dt_seconds <= 0 or duration_seconds <= 0:
        raise ValueError("duration_seconds and dt_seconds must be positive")
    steps = int(round(duration_seconds / dt_seconds))
    if steps <= 0 or abs(steps * dt_seconds - duration_seconds) > 1.0e-6:
        raise ValueError("duration must be an integer multiple of dt")
    return steps


def load_postrun_input_checksums(path: Path) -> dict[str, str]:
    """Reuse the verified checksums for the unchanged Stage 13 input bundle."""
    supplement = json.loads(path.read_text(encoding="utf-8"))
    checksums = {}
    for record in supplement["input_files"]:
        relative = record["path"]
        source = ROOT / relative
        stat = source.stat()
        if stat.st_size != record["actual_size_bytes"]:
            raise ValueError(f"input size changed since checksum audit: {source}")
        recorded_mtime = datetime.fromisoformat(record["mtime_utc"]).timestamp()
        if abs(stat.st_mtime - recorded_mtime) > 1.0:
            raise ValueError(f"input mtime changed since checksum audit: {source}")
        checksums[relative] = record["sha256"]
    return checksums


def fortran_days_argument(duration_seconds: int, dt_seconds: int) -> str:
    """Encode an exact duration for iceberg_run's real-valued days argument."""
    steps = exact_steps_from_duration(duration_seconds, dt_seconds)
    days_value = duration_seconds / 86400.0
    argument = repr(days_value)
    if int(float(argument) * 86400.0 / dt_seconds) != steps:
        raise ValueError(
            f"days argument {argument} does not reproduce {steps} steps at dt={dt_seconds}"
        )
    return argument


def stage12_track_end_seconds(case_id: str, dt_seconds: int) -> int:
    """Read the exact last archived Stage 12.20 time, aligned to the model step."""
    reference = STAGE12_RUNS / case_id / "run.nc"
    if not reference.is_file():
        raise FileNotFoundError(f"missing Stage 12.20 reference: {reference}")
    with xr.open_dataset(reference) as dataset:
        times = dataset["time"].values
    if len(times) < 2:
        raise ValueError(f"{reference}: expected at least two time records")
    steps = exact_steps_from_duration(float(times[-1]), dt_seconds)
    if len(times) != steps + 1:
        raise ValueError(
            f"{reference}: {len(times)} records do not match {steps} model steps"
        )
    return steps * dt_seconds


def parse_hindcast_summary(stdout: str) -> dict | None:
    for line in stdout.splitlines():
        if not line.startswith("HINDCAST_SUMMARY"):
            continue
        try:
            values = [float(value.replace("D", "E")) for value in line.split()[1:]]
        except ValueError:
            return None
        if len(values) < 10:
            return None
        return {
            "final_volume_m3": values[0],
            "initial_volume_m3": values[1],
            "basal_loss_kg": values[2],
            "lateral_loss_kg": values[3],
            "surface_loss_kg": values[4],
            "vapor_loss_kg": values[5],
            "wave_loss_kg": values[6],
            "mean_wetted_area_m2": values[7],
            "simulated_seconds": values[8],
            "final_mass_kg": values[9],
            "mean_delta_t_degC": values[10] if len(values) > 10 else None,
        }
    return None


def infer_early_stop(stdout: str, stderr: str) -> str | None:
    text = stdout + "\n" + stderr
    if "melted away" in text or "voxel mass reached zero" in text:
        return "MELTED_OUT"
    if "END OF FORCING" in text or "primary ocean profile unavailable" in text:
        return "STOPPED_FORCING"
    if "ocean cooling crosses Tf" in text:
        return "INVALID_COOLING_TF"
    return None


def threshold_time_seconds(time_values: list, mass_values: list, remaining_fraction: float) -> float | None:
    if not time_values or len(time_values) != len(mass_values):
        return None
    target = float(mass_values[0]) * remaining_fraction
    crossing = next((i for i, value in enumerate(mass_values) if float(value) <= target), None)
    if crossing is None:
        return None
    if crossing == 0:
        return float(time_values[0])
    m0, m1 = float(mass_values[crossing - 1]), float(mass_values[crossing])
    t0, t1 = float(time_values[crossing - 1]), float(time_values[crossing])
    if abs(m0 - m1) < 1.0e-12:
        return t1
    return t0 + (m0 - target) * (t1 - t0) / (m0 - m1)


def float32_scale_tolerance(
    reference_values,
    floor: float,
    spacings: float,
) -> np.ndarray:
    """Absolute tolerance at least ``floor`` and ``spacings`` float32 ULPs."""
    values = np.asarray(reference_values, dtype=np.float64)
    spacing = np.spacing(np.asarray(reference_values, dtype=np.float32)).astype(np.float64)
    return np.maximum(floor, spacings * spacing)


def compare_calved_events(reference: Path, candidate: Path) -> dict:
    """Require the same event count/time/geometry and near-equal event mass."""
    ref_csv = Path(str(reference) + "_calved.csv")
    out_csv = Path(str(candidate) + "_calved.csv")
    ref_exists, out_exists = ref_csv.is_file(), out_csv.is_file()
    result = {
        "passed": False,
        "reference_events": None,
        "candidate_events": None,
        "max_event_mass_diff_kg": None,
        "errors": [],
    }
    if ref_exists != out_exists:
        result["errors"].append("calved-event CSV exists for only one run")
        return result
    if not ref_exists:
        result["reference_events"] = 0
        result["candidate_events"] = 0
        result["passed"] = True
        return result

    with ref_csv.open(newline="", encoding="utf-8") as stream:
        ref_rows = list(csv.DictReader(stream))
    with out_csv.open(newline="", encoding="utf-8") as stream:
        out_rows = list(csv.DictReader(stream))
    result["reference_events"] = len(ref_rows)
    result["candidate_events"] = len(out_rows)
    if len(ref_rows) != len(out_rows):
        result["errors"].append("calved-event counts differ")
        return result

    geometry_fields = ("time_s", "size_x_m", "size_y_m", "size_z_m", "cells")
    max_mass_diff = 0.0
    for index, (ref_row, out_row) in enumerate(zip(ref_rows, out_rows)):
        for field in geometry_fields:
            if float(ref_row[field]) != float(out_row[field]):
                result["errors"].append(
                    f"calved event {index} differs in {field}: "
                    f"{ref_row[field]} vs {out_row[field]}"
                )
        max_mass_diff = max(
            max_mass_diff,
            abs(float(ref_row["mass_kg"]) - float(out_row["mass_kg"])),
        )
    result["max_event_mass_diff_kg"] = max_mass_diff
    mass_limit = float32_scale_tolerance(
        [float(row["mass_kg"]) for row in ref_rows],
        LONG_HORIZON_TOLERANCES["calved_mass_floor_kg"],
        LONG_HORIZON_TOLERANCES["calved_mass_float32_spacings"],
    ).max()
    if max_mass_diff > mass_limit:
        result["errors"].append(
            f"calved event mass differs by {max_mass_diff} kg "
            f"(limit {mass_limit} kg)"
        )
    result["passed"] = not result["errors"]
    return result


def compare_control(
    reference: Path,
    candidate: Path,
    expected_records: int,
    *,
    long_horizon_tolerance: bool = False,
    dt_seconds: int = 3600,
) -> dict:
    """Compare zero-offset output with its Stage 12.20 reference."""
    comparison = {
        "reference": str(reference.relative_to(ROOT)),
        "candidate": str(candidate.relative_to(ROOT)),
        "expected_records": expected_records,
        "passed": False,
        "exact_variable_max_abs_diff": {},
        "basal_loss_max_abs_diff_kg": None,
        "errors": [],
        "mode": "long_horizon_scale_aware" if long_horizon_tolerance else "exact",
        "variable_tolerances": (
            LONG_HORIZON_TOLERANCES.copy() if long_horizon_tolerance else {}
        ),
    }
    if not reference.is_file() or not candidate.is_file():
        comparison["errors"].append("reference or candidate NetCDF is missing")
        return comparison

    with xr.open_dataset(reference) as ref, xr.open_dataset(candidate) as out:
        if ref.sizes.get("time") < expected_records or out.sizes.get("time") != expected_records:
            comparison["errors"].append(
                f"time lengths differ: reference={ref.sizes.get('time')}, "
                f"candidate={out.sizes.get('time')}, expected={expected_records}"
            )
            return comparison

        ref_time = np.asarray(
            ref["time"].values[:expected_records], dtype=np.float64
        )
        terminal_grounding = False
        if long_horizon_tolerance:
            if "grounded" not in ref:
                comparison["errors"].append(
                    "missing reference grounded flag for terminal-step check"
                )
            else:
                ref_grounded = np.asarray(
                    ref["grounded"].values[:expected_records], dtype=np.int64
                )
                terminal_grounding = bool(ref_grounded[-1] == 1)
        compare_records = expected_records - 1 if terminal_grounding else expected_records
        comparison["terminal_grounding_exception"] = {
            "applied": terminal_grounding,
            "reference_final_grounded": (
                int(np.asarray(ref["grounded"].values[expected_records - 1]))
                if "grounded" in ref else None
            ),
            "candidate_final_grounded": (
                int(np.asarray(out["grounded"].values[expected_records - 1]))
                if "grounded" in out else None
            ),
            "records_compared_under_d86": compare_records,
            "expected_records": expected_records,
            "terminal_checks": {},
        }

        for name in CONTROL_EXACT_VARIABLES:
            if name not in ref or name not in out:
                comparison["errors"].append(f"missing comparison variable {name}")
                continue
            ref_values = np.asarray(
                ref[name].values[:compare_records], dtype=np.float64
            )
            out_values = np.asarray(
                out[name].values[:compare_records], dtype=np.float64
            )
            if len(ref_values) != len(out_values):
                comparison["errors"].append(f"length mismatch for {name}")
                continue
            if not (
                np.all(np.isfinite(ref_values))
                and np.all(np.isfinite(out_values))
            ):
                comparison["errors"].append(f"non-finite values in {name}")
                continue
            differences = np.abs(ref_values - out_values)
            max_diff = float(differences.max(initial=0.0))
            comparison["exact_variable_max_abs_diff"][name] = max_diff

            if not long_horizon_tolerance:
                if max_diff > 0.0:
                    comparison["errors"].append(f"{name} differs (max abs={max_diff})")
                continue

            if name == "time":
                limit = np.zeros_like(differences)
            elif name == "mass":
                limit = float32_scale_tolerance(
                    ref_values,
                    LONG_HORIZON_TOLERANCES["mass_floor_kg"],
                    LONG_HORIZON_TOLERANCES["mass_float32_spacings"],
                )
            elif name == "draft":
                limit = float32_scale_tolerance(
                    ref_values,
                    LONG_HORIZON_TOLERANCES["draft_floor_m"],
                    LONG_HORIZON_TOLERANCES["draft_float32_spacings"],
                )
            elif name in ("ocean_T_draft", "ocean_S_draft"):
                limit = np.full_like(
                    differences, LONG_HORIZON_TOLERANCES[name]
                )
            else:
                continue
            bad = np.flatnonzero(differences > limit)
            if bad.size:
                index = int(bad[0])
                comparison["errors"].append(
                    f"{name} exceeds scaled tolerance at index {index}, "
                    f"day {ref_time[index] / 86400.0:.6f}: "
                    f"|Δ|={differences[index]:.9g}, limit={limit[index]:.9g}, "
                    f"ref={ref_values[index]:.9g}, out={out_values[index]:.9g}"
                )

        if not long_horizon_tolerance:
            if "mass_loss_basal" not in ref or "mass_loss_basal" not in out:
                comparison["errors"].append("missing comparison variable mass_loss_basal")
            else:
                ref_values = np.asarray(
                    ref["mass_loss_basal"].values[:compare_records],
                    dtype=np.float64,
                )
                out_values = np.asarray(
                    out["mass_loss_basal"].values[:compare_records],
                    dtype=np.float64,
                )
                if not (
                    np.all(np.isfinite(ref_values))
                    and np.all(np.isfinite(out_values))
                ):
                    comparison["errors"].append("non-finite values in mass_loss_basal")
                    return comparison
                max_diff = float(np.abs(ref_values - out_values).max(initial=0.0))
                comparison["basal_loss_max_abs_diff_kg"] = max_diff
                if max_diff > BASAL_LOSS_TOL_KG:
                    comparison["errors"].append(
                        f"mass_loss_basal differs by {max_diff} kg "
                        f"(limit {BASAL_LOSS_TOL_KG} kg)"
                    )

        if long_horizon_tolerance:
            for name in (
                "mass_loss_basal",
                "mass_loss_lateral",
                "mass_loss_surface",
                "mass_loss_vapor",
                "mass_loss_wave",
            ):
                if name not in ref or name not in out:
                    comparison["errors"].append(f"missing component loss {name}")
                    continue
                ref_values = np.asarray(
                    ref[name].values[:compare_records], dtype=np.float64
                )
                out_values = np.asarray(
                    out[name].values[:compare_records], dtype=np.float64
                )
                if not (
                    np.all(np.isfinite(ref_values))
                    and np.all(np.isfinite(out_values))
                ):
                    comparison["errors"].append(f"non-finite values in {name}")
                    continue
                cumulative_ref = np.cumsum(ref_values)
                cumulative_out = np.cumsum(out_values)
                differences = np.abs(cumulative_ref - cumulative_out)
                limit = np.maximum(
                    LONG_HORIZON_TOLERANCES["component_cumulative_floor_kg"],
                    LONG_HORIZON_TOLERANCES["component_cumulative_relative"]
                    * np.maximum(np.abs(cumulative_ref), 1.0),
                )
                max_diff = float(differences.max(initial=0.0))
                comparison[f"{name}_cumulative_max_abs_diff_kg"] = max_diff
                if name == "mass_loss_basal":
                    comparison["basal_loss_max_abs_diff_kg"] = float(
                        np.abs(ref_values - out_values).max(initial=0.0)
                    )
                bad = np.flatnonzero(differences > limit)
                if bad.size:
                    index = int(bad[0])
                    comparison["errors"].append(
                        f"{name} cumulative sum exceeds tolerance at index {index}, "
                        f"day {ref_time[index] / 86400.0:.6f}: "
                        f"|Δ|={differences[index]:.9g} kg, "
                        f"limit={limit[index]:.9g} kg, "
                        f"ref_total={cumulative_ref[index]:.9g} kg"
                    )

            for name in ("calved_mass", "calved_events"):
                if name not in ref or name not in out:
                    comparison["errors"].append(f"missing calving comparison variable {name}")
                    continue
                ref_values = np.asarray(
                    ref[name].values[:compare_records], dtype=np.float64
                )
                out_values = np.asarray(
                    out[name].values[:compare_records], dtype=np.float64
                )
                if len(ref_values) != len(out_values):
                    comparison["errors"].append(f"length mismatch for {name}")
                    continue
                differences = np.abs(ref_values - out_values)
                max_diff = float(differences.max(initial=0.0))
                comparison[f"{name}_max_abs_diff"] = max_diff
                if name == "calved_mass":
                    limit = float32_scale_tolerance(
                        ref_values,
                        LONG_HORIZON_TOLERANCES["calved_mass_floor_kg"],
                        LONG_HORIZON_TOLERANCES["calved_mass_float32_spacings"],
                    )
                else:
                    limit = np.zeros_like(differences)
                bad = np.flatnonzero(differences > limit)
                if bad.size:
                    index = int(bad[0])
                    comparison["errors"].append(
                        f"{name} differs at index {index}, "
                        f"day {ref_time[index] / 86400.0:.6f}: "
                        f"|Δ|={differences[index]:.9g}, "
                        f"limit={limit[index]:.9g}"
                    )

            comparison["calved_event_csv"] = compare_calved_events(
                reference, candidate
            )
            if not comparison["calved_event_csv"]["passed"]:
                comparison["errors"].extend(
                    comparison["calved_event_csv"]["errors"]
                )

            if terminal_grounding:
                terminal = comparison["terminal_grounding_exception"]["terminal_checks"]

                def terminal_check(label: str, ref_value: float, out_value: float,
                                   relative_limit: float) -> None:
                    scale = max(abs(float(ref_value)), 1.0)
                    relative = abs(float(ref_value) - float(out_value)) / scale
                    passed = relative <= relative_limit
                    terminal[label] = {
                        "reference": float(ref_value),
                        "candidate": float(out_value),
                        "relative_difference": relative,
                        "relative_limit": relative_limit,
                        "passed": passed,
                    }
                    if not passed:
                        comparison["errors"].append(
                            f"terminal grounding step {label} differs by "
                            f"{relative:.6g} relative (limit {relative_limit:.6g})"
                        )

                terminal_check(
                    "mass",
                    float(ref["mass"].values[expected_records - 1]),
                    float(out["mass"].values[expected_records - 1]),
                    LONG_HORIZON_TOLERANCES["terminal_grounding_mass_relative"],
                )
                terminal_check(
                    "draft",
                    float(ref["draft"].values[expected_records - 1]),
                    float(out["draft"].values[expected_records - 1]),
                    LONG_HORIZON_TOLERANCES["terminal_grounding_draft_relative"],
                )
                for name in (
                    "mass_loss_basal",
                    "mass_loss_lateral",
                    "mass_loss_surface",
                    "mass_loss_vapor",
                    "mass_loss_wave",
                ):
                    if name not in ref or name not in out:
                        continue
                    ref_total = float(
                        np.cumsum(
                            np.asarray(
                                ref[name].values[:expected_records],
                                dtype=np.float64,
                            )
                        )[-1]
                    )
                    out_total = float(
                        np.cumsum(
                            np.asarray(
                                out[name].values[:expected_records],
                                dtype=np.float64,
                            )
                        )[-1]
                    )
                    terminal_check(
                        f"{name}_cumulative_total",
                        ref_total,
                        out_total,
                        LONG_HORIZON_TOLERANCES[
                            "terminal_grounding_component_relative"
                        ],
                    )

            if "mass" in ref and "mass" in out:
                ref_time = ref["time"].values[:expected_records].tolist()
                out_time = out["time"].values[:expected_records].tolist()
                crossings = {}
                for label, fraction in (("t50", 0.50), ("t90", 0.10), ("t99", 0.01)):
                    reference_time = threshold_time_seconds(
                        ref_time, ref["mass"].values[:expected_records].tolist(), fraction
                    )
                    candidate_time = threshold_time_seconds(
                        out_time, out["mass"].values[:expected_records].tolist(), fraction
                    )
                    crossings[label] = {
                        "reference_seconds": reference_time,
                        "candidate_seconds": candidate_time,
                        "difference_seconds": (
                            abs(reference_time - candidate_time)
                            if reference_time is not None and candidate_time is not None
                            else None
                        ),
                        "passed": (
                            reference_time is None and candidate_time is None
                        ) or (
                            reference_time is not None
                            and candidate_time is not None
                            and abs(reference_time - candidate_time) <= dt_seconds
                        ),
                    }
                    if not crossings[label]["passed"]:
                        comparison["errors"].append(
                            f"{label} crossing differs: "
                            f"{reference_time} s vs {candidate_time} s"
                        )
                comparison["threshold_crossings"] = crossings

    comparison["passed"] = not comparison["errors"]
    return comparison


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def summarize_files(run_dir: Path, run_nc: Path) -> dict:
    files = {}
    for suffix in ("", "_forces.csv", "_energy.csv", "_voxel.nc", "_calved.csv", "_grounded.csv"):
        path = Path(str(run_nc) + suffix)
        if path.is_file():
            files[suffix or "_run.nc"] = {
                "path": str(path.relative_to(ROOT)),
                "size_bytes": path.stat().st_size,
                "sha256": sha256_file(path),
            }
    log_path = run_dir / "run.log"
    if log_path.is_file():
        files["run.log"] = {
            "path": str(log_path.relative_to(ROOT)),
            "size_bytes": log_path.stat().st_size,
            "sha256": sha256_file(log_path),
        }
    return files


def ensure_run_dir_available(
    output_root: Path,
    case_id: str,
    delta_t: float,
    *,
    resume: bool,
) -> None:
    """Reject existing run directories; on resume allow only empty leftovers."""
    run_dir = output_root / case_id / offset_tag(delta_t)
    if not run_dir.exists():
        return
    if resume and run_dir.is_dir() and not any(run_dir.iterdir()):
        run_dir.rmdir()
        return
    raise SystemExit(
        f"run directory exists and needs review before starting: {run_dir}"
    )


def run_case(
    binary: Path,
    output_root: Path,
    case_id: str,
    delta_t: float,
    duration_seconds: int,
    dt_seconds: int,
    timeout_seconds: int,
    track: Path,
    track_meta: dict,
    input_checksums: dict[str, str] | None = None,
) -> dict:
    year, lat0, lon0 = CASES[case_id]
    daily = GLORYS_ROOT / str(year) / f"glorys12_barents_{year}_daily.nc"
    era5 = ERA5_ROOT / str(year) / f"era5_{year}_daily.nc"
    for required in (daily, era5, STATIC_FILE, GRID_FILE):
        if not required.is_file():
            raise FileNotFoundError(f"required Stage 13 input is absent: {required}")

    run_dir = output_root / case_id / offset_tag(delta_t)
    run_dir.mkdir(parents=True, exist_ok=False)
    run_nc = run_dir / "run.nc"
    epoch = int(datetime(year, 1, 1, tzinfo=timezone.utc).timestamp())
    start_date = f"{year}0101"
    steps = exact_steps_from_duration(duration_seconds, dt_seconds)
    days_argument = fortran_days_argument(duration_seconds, dt_seconds)
    command = [
        str(binary),
        str(lat0), str(lon0), "100", "100", "100",
        days_argument, str(dt_seconds), str(run_nc),
        "--strict-ocean", "--stop-on-grounding",
        "--prescribed_trajectory", str(track),
        "--ocean-temp-offset", f"{delta_t:.2f}",
        "--track-atmosphere",
        "--epoch", str(epoch),
        "--start-date", start_date,
        str(daily), str(STATIC_FILE), str(era5),
    ]

    env = os.environ.copy()
    env.update({
        "VOXEL_ENABLED": "true",
        "VOXEL_NX": "100", "VOXEL_NY": "100", "VOXEL_NZ": "100",
        "VOXEL_DX": "1", "VOXEL_DY": "1", "VOXEL_DZ": "1",
        "VOXEL_T_INIT": "-10", "VOXEL_PHI_INIT": "1",
        "VOXEL_PHI_CONN": "0.3", "VOXEL_CONNECTIVITY_HOURS": "6",
        "ICEBERG_WAVE_EROSION": "false", "ICEBERG_STOKES_DRIFT": "false",
    })
    started = datetime.now(timezone.utc).isoformat()
    try:
        process = subprocess.run(
            command,
            capture_output=True,
            text=True,
            env=env,
            timeout=timeout_seconds,
            cwd=ROOT,
        )
        stdout, stderr, returncode = process.stdout, process.stderr, process.returncode
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        returncode = None

    log_path = run_dir / "run.log"
    log_path.write_text(
        "COMMAND: " + json.dumps(command) + "\n"
        + f"RETURN_CODE: {returncode}\n"
        + "\n--- STDOUT ---\n" + stdout
        + "\n--- STDERR ---\n" + stderr,
        encoding="utf-8",
    )
    summary = parse_hindcast_summary(stdout)
    early_stop = infer_early_stop(stdout, stderr)
    if returncode is None:
        status = "TIMEOUT"
    elif returncode != 0 and early_stop == "INVALID_COOLING_TF":
        status = "INVALID_COOLING_TF"
    elif returncode != 0:
        status = "FAILED"
    elif summary is None:
        status = "NO_SUMMARY"
    elif summary["simulated_seconds"] < duration_seconds - dt_seconds:
        status = early_stop or "SHORT_RUN"
    else:
        status = "COMPLETE"

    return {
        "case": case_id,
        "year": year,
        "delta_t_degC": delta_t,
        "duration_days_requested": duration_seconds / 86400.0,
        "duration_seconds_requested": duration_seconds,
        "duration_steps_requested": steps,
        "dt_seconds": dt_seconds,
        "trajectory": track_meta,
        "inputs": {
            "glorys": str(daily.relative_to(ROOT)),
            "glorys_size_bytes": daily.stat().st_size,
            "glorys_sha256": (input_checksums or {}).get(str(daily.relative_to(ROOT))),
            "era5": str(era5.relative_to(ROOT)),
            "era5_size_bytes": era5.stat().st_size,
            "era5_sha256": (input_checksums or {}).get(str(era5.relative_to(ROOT))),
            "grid": str(GRID_FILE.relative_to(ROOT)),
            "grid_size_bytes": GRID_FILE.stat().st_size,
            "grid_sha256": (input_checksums or {}).get(str(GRID_FILE.relative_to(ROOT))),
            "static": str(STATIC_FILE.relative_to(ROOT)),
            "static_size_bytes": STATIC_FILE.stat().st_size,
            "static_sha256": (input_checksums or {}).get(str(STATIC_FILE.relative_to(ROOT))),
        },
        "command": command,
        "started_utc": started,
        "finished_utc": datetime.now(timezone.utc).isoformat(),
        "returncode": returncode,
        "status": status,
        "early_stop": early_stop,
        "log": str(log_path.relative_to(ROOT)),
        "summary": summary,
        "files": summarize_files(run_dir, run_nc),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=None)
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument(
        "--track-end",
        action="store_true",
        help="use each Stage 12.20 reference's exact final timestamp instead of --days",
    )
    parser.add_argument("--dt", type=int, default=3600)
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument(
        "--offsets",
        type=parse_offsets,
        default=DEFAULT_OFFSETS,
        help="comma-separated deg C offsets; must include 0",
    )
    parser.add_argument("--case", action="append", choices=tuple(CASES), default=[])
    parser.add_argument(
        "--resume",
        action="store_true",
        help="resume an existing batch after verifying its configuration and completed runs",
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=Path("data/validation/stage13/primary_30d_v2"),
    )
    args = parser.parse_args()

    if args.dt <= 0 or args.timeout <= 0 or (not args.track_end and args.days <= 0):
        parser.error("dt/timeout and the selected duration must be positive")
    if not args.track_end and (args.days * 86400) % args.dt != 0:
        parser.error("days*86400 must be divisible by dt")

    binary = find_binary(args.binary)
    output_root = args.output_root if args.output_root.is_absolute() else ROOT / args.output_root
    manifest_path = output_root / "run_manifest.json"
    resume_manifest = None
    if output_root.exists() and any(output_root.iterdir()):
        if not args.resume:
            raise SystemExit(f"refusing to overwrite nonempty output directory: {output_root}")
        if not manifest_path.is_file():
            raise SystemExit(f"--resume requires {manifest_path}")
        resume_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    elif args.resume:
        raise SystemExit(f"--resume requested but {output_root} is empty")
    output_root.mkdir(parents=True, exist_ok=True)
    tracks_dir = output_root / "tracks"
    tracks_dir.mkdir(parents=True, exist_ok=True)

    selected_cases = args.case or list(CASES)
    if args.track_end:
        duration_seconds_by_case = {
            case_id: stage12_track_end_seconds(case_id, args.dt)
            for case_id in selected_cases
        }
        supplement_path = (
            ROOT / "data/validation/stage13/primary_30d_v2/provenance_supplement.json"
        )
        input_checksums = load_postrun_input_checksums(supplement_path)
    else:
        duration_seconds_by_case = {
            case_id: args.days * 86400 for case_id in selected_cases
        }
        input_checksums = {}
    source_revision = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()
    git_status = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    dirty_worktree = bool(git_status.stdout.strip())
    duration_mode = "stage12_track_end" if args.track_end else "fixed_days"
    control_gate_mode = (
        "long_horizon_scale_aware" if args.track_end
        else "exact_except_basal_0p02kg"
    )
    control_gate_tolerances = (
        {**LONG_HORIZON_TOLERANCES, "mass_loss_basal": BASAL_LOSS_TOL_KG,
         "t50/t90/t99_seconds": args.dt, "calved_event_geometry": "exact"}
        if args.track_end else {"mass_loss_basal_kg": BASAL_LOSS_TOL_KG}
    )
    runner_path = Path(__file__).resolve()
    executable_sha = sha256_file(binary)
    if resume_manifest is not None:
        manifest = resume_manifest
        if manifest.get("stage") != "13":
            raise SystemExit("resume manifest is not a Stage 13 manifest")
        if manifest.get("duration_mode") != duration_mode:
            raise SystemExit("resume manifest duration mode does not match")
        if set(manifest.get("selected_cases", [])) != set(selected_cases):
            raise SystemExit("resume manifest selected cases do not match")
        if {
            float(value) for value in manifest.get("candidate_offsets_degC", [])
        } != {float(value) for value in args.offsets}:
            raise SystemExit("resume manifest offsets do not match")
        if manifest.get("duration_seconds_by_case") != duration_seconds_by_case:
            raise SystemExit("resume manifest per-case durations do not match")
        if manifest.get("control_gate_mode") != control_gate_mode:
            raise SystemExit("resume manifest control-gate mode does not match")
        if manifest.get("dt_seconds") != args.dt:
            raise SystemExit("resume manifest dt does not match")
        if manifest.get("executable_sha256") != executable_sha:
            raise SystemExit("resume executable hash does not match the manifest")
        manifest.setdefault("resume_history", []).append({
            "resumed_utc": datetime.now(timezone.utc).isoformat(),
            "completed_runs_before": len(manifest.get("runs", [])),
            "runner_script_sha256_before": manifest.get("runner_script_sha256"),
        })
        manifest["status"] = "RUNNING"
        manifest["source_commit"] = manifest.get("source_commit", source_revision)
        manifest["worktree_changes_present"] = dirty_worktree
        manifest["executable"] = (
            str(binary.relative_to(ROOT)) if binary.is_relative_to(ROOT) else str(binary)
        )
        manifest["runner_script"] = str(runner_path.relative_to(ROOT))
        manifest["runner_script_sha256"] = sha256_file(runner_path)
        manifest["track_exporter_sha256"] = sha256_file(
            runner_path.parent / "stage13_prepare_tracks.py"
        )
        manifest["control_gate_tolerances"] = control_gate_tolerances
    else:
        manifest = {
            "stage": "13",
            "study": "controlled ocean-temperature sensitivity",
            "arm": "prescribed baseline trajectories",
            "status": "RUNNING",
            "source_commit": source_revision,
            "worktree_changes_present": dirty_worktree,
            "executable": (
                str(binary.relative_to(ROOT))
                if binary.is_relative_to(ROOT) else str(binary)
            ),
            "executable_sha256": executable_sha,
            "runner_script": str(runner_path.relative_to(ROOT)),
            "runner_script_sha256": sha256_file(runner_path),
            "track_exporter_sha256": sha256_file(
                runner_path.parent / "stage13_prepare_tracks.py"
            ),
            "duration_mode": duration_mode,
            "duration_days": None if args.track_end else args.days,
            "duration_days_by_case": {
                case_id: duration_seconds / 86400.0
                for case_id, duration_seconds in duration_seconds_by_case.items()
            },
            "duration_seconds_by_case": duration_seconds_by_case,
            "input_checksum_supplement": (
                str(supplement_path.relative_to(ROOT)) if args.track_end else None
            ),
            "control_gate_mode": control_gate_mode,
            "control_gate_tolerances": control_gate_tolerances,
            "dt_seconds": args.dt,
            "candidate_offsets_degC": list(args.offsets),
            "selected_cases": selected_cases,
            "cases": {},
            "runs": [],
            "zero_control_gate": "PENDING",
        }
    write_json(manifest_path, manifest)

    track_files = {}
    for case_id in selected_cases:
        year, start_lat, start_lon = CASES[case_id]
        duration_seconds = duration_seconds_by_case[case_id]
        forces_csv = STAGE12_RUNS / case_id / "run.nc_forces.csv"
        if not forces_csv.is_file():
            raise SystemExit(f"missing Stage 12.20 force diagnostics: {forces_csv}")
        existing_case = manifest["cases"].get(case_id)
        if args.resume and existing_case:
            if existing_case.get("duration_seconds") != duration_seconds:
                raise SystemExit(f"resume track duration differs for {case_id}")
            track_meta = existing_case["trajectory"]
            track = Path(track_meta["output"])
            if not track.is_absolute():
                track = ROOT / track
            if not track.is_file():
                raise SystemExit(f"resume track is missing: {track}")
            if sha256_file(track) != track_meta["output_sha256"]:
                raise SystemExit(f"resume track hash differs: {track}")
            if sha256_file(forces_csv) != track_meta["input_sha256"]:
                raise SystemExit(f"resume source-forces hash differs: {forces_csv}")
            track_files[case_id] = (track, track_meta)
            print(f"REUSE TRACK {case_id}: {track}", flush=True)
            continue

        track = tracks_dir / f"{case_id}_{duration_seconds // 3600}h_uvw.csv"
        track_meta = export_track(
            forces_csv,
            track,
            start_lat,
            start_lon,
            duration_seconds,
            args.dt,
        )
        track_files[case_id] = (track, track_meta)
        manifest["cases"][case_id] = {
            "year": year,
            "start_lat_lon_deg": [start_lat, start_lon],
            "duration_seconds": duration_seconds,
            "duration_days": duration_seconds / 86400.0,
            "stage12_forces_csv": str(forces_csv.relative_to(ROOT)),
            "trajectory": track_meta,
        }
        write_json(manifest_path, manifest)

    existing_by_key = {
        (entry["case"], float(entry["delta_t_degC"])): entry
        for entry in manifest.get("runs", [])
    }
    zero_controls = []
    for case_id in selected_cases:
        key = (case_id, 0.0)
        existing = existing_by_key.get(key)
        if args.resume and existing is not None:
            if (
                existing.get("status") == "COMPLETE"
                and existing.get("control_comparison", {}).get("passed")
            ):
                zero_controls.append(existing)
                print(f"REUSE CONTROL {case_id}: COMPLETE; comparison=True", flush=True)
                continue
            raise SystemExit(
                f"existing control needs review before resume: "
                f"{case_id} status={existing.get('status')}"
            )

        ensure_run_dir_available(
            output_root, case_id, 0.0, resume=args.resume
        )
        track, track_meta = track_files[case_id]
        result = run_case(
            binary, output_root, case_id, 0.0, duration_seconds_by_case[case_id], args.dt,
            args.timeout, track, track_meta, input_checksums,
        )
        reference = STAGE12_RUNS / case_id / "run.nc"
        candidate = output_root / case_id / offset_tag(0.0) / "run.nc"
        if result["status"] == "COMPLETE":
            result["control_comparison"] = compare_control(
                reference,
                candidate,
                duration_seconds_by_case[case_id] // args.dt + 1,
                long_horizon_tolerance=args.track_end,
                dt_seconds=args.dt,
            )
            if not result["control_comparison"]["passed"]:
                result["status"] = "CONTROL_MISMATCH"
        zero_controls.append(result)
        manifest["runs"].append(result)
        existing_by_key[key] = result
        write_json(manifest_path, manifest)
        print(
            f"CONTROL {case_id}: {result['status']}; "
            f"comparison={result.get('control_comparison', {}).get('passed')}",
            flush=True,
        )
        if (
            result["status"] != "COMPLETE"
            or not result.get("control_comparison", {}).get("passed")
        ):
            manifest["status"] = "STOPPED_CONTROL_GATE"
            manifest["zero_control_gate"] = "FAIL"
            manifest["failed_runs"] = [{
                "case": case_id,
                "delta_t_degC": 0.0,
                "status": result["status"],
            }]
            write_json(manifest_path, manifest)
            print("STOPPED before perturbations because a zero control failed", flush=True)
            return 1

    if not all(
        result["status"] == "COMPLETE"
        and result.get("control_comparison", {}).get("passed")
        for result in zero_controls
    ):
        manifest["status"] = "STOPPED_CONTROL_GATE"
        manifest["zero_control_gate"] = "FAIL"
        write_json(manifest_path, manifest)
        return 1

    manifest["zero_control_gate"] = "PASS"
    write_json(manifest_path, manifest)
    nonzero_offsets = [offset for offset in args.offsets if abs(offset) >= 1.0e-12]
    for case_id in selected_cases:
        track, track_meta = track_files[case_id]
        for delta_t in nonzero_offsets:
            key = (case_id, float(delta_t))
            existing = existing_by_key.get(key)
            if args.resume and existing is not None:
                if existing.get("status") in {
                    *VALID_COMPLETION_STATUSES, "INVALID_COOLING_TF"
                }:
                    print(
                        f"REUSE SCENARIO {case_id} dT={delta_t:+.2f}: "
                        f"{existing.get('status')}",
                        flush=True,
                    )
                    continue
                raise SystemExit(
                    f"existing perturbed run needs review before resume: "
                    f"{case_id} dT={delta_t:+.2f} status={existing.get('status')}"
                )

            ensure_run_dir_available(
                output_root, case_id, delta_t, resume=args.resume
            )
            result = run_case(
                binary,
                output_root,
                case_id,
                delta_t,
                duration_seconds_by_case[case_id],
                args.dt,
                args.timeout, track, track_meta,
                input_checksums,
            )
            manifest["runs"].append(result)
            existing_by_key[key] = result
            write_json(manifest_path, manifest)
            print(f"SCENARIO {case_id} dT={delta_t:+.2f}: {result['status']}", flush=True)

    failed_runs = [
        run for run in manifest["runs"]
        if float(run["delta_t_degC"]) != 0.0
        and run["status"] not in VALID_COMPLETION_STATUSES
    ]
    manifest["status"] = "COMPLETE" if not failed_runs else "PARTIAL_WITH_INVALID_OR_FAILED_RUNS"
    manifest["failed_runs"] = [
        {"case": run["case"], "delta_t_degC": run["delta_t_degC"], "status": run["status"]}
        for run in failed_runs
    ]
    write_json(manifest_path, manifest)
    print(f"MATRIX {manifest['status']}: {manifest_path.relative_to(ROOT)}", flush=True)
    return 0 if not failed_runs else 1


if __name__ == "__main__":
    raise SystemExit(main())
