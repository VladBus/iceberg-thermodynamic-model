#!/usr/bin/env python3
"""Manifest-driven lifetime-threshold analysis for Stage 13 track-end runs.

Runs stop at the exact final timestamp of their archived Stage 12.20 path.
Threshold times not reached before a model stop or track endpoint are recorded
as censored, never extrapolated.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from netCDF4 import Dataset

from stage13_primary_matrix import (
    INVARIANT_FIELDS,
    OFFSET_COLORS,
    OFFSET_LABELS,
    OFFSETS,
    plot_voxel_comparison,
    read_energy,
    read_nc_array,
    thermal_forcing_at_draft,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MANIFEST = Path("data/validation/stage13/primary_track_end_v1/run_manifest.json")
DEFAULT_FIGURE_DIR = Path("docs/wiki/stages/stage13/figures/track_end")
DEFAULT_EVIDENCE_DIR = Path("docs/wiki/stages/stage13/evidence/track_end")
OUTPUT_STATUSES = {"COMPLETE", "MELTED_OUT", "STOPPED_FORCING"}
NEAR_ZERO_MASS_FRACTION = 1.0e-4
THRESHOLDS = (("t50", 0.50), ("t90", 0.10), ("t99", 0.01))
NC_FIELDS = (
    "time",
    "mass",
    "draft",
    "latitude",
    "longitude",
    "ocean_T_draft",
    "ocean_S_draft",
    "voxel_mass_loss_basal",
    "voxel_mass_loss_lateral",
    "voxel_mass_loss_surface",
    "voxel_mass_loss_flush",
    "calved_mass",
    "grounded",
    "air_T",
    "air_u10",
    "air_v10",
    "siconc",
)

SUMMARY_FIELDS = (
    "case",
    "year",
    "delta_t_degC",
    "status",
    "analysis_status",
    "early_stop",
    "requested_track_end_days",
    "actual_end_days",
    "records",
    "final_mass_kg",
    "mass_loss_pct",
    "paired_mass_change_at_same_time_kg",
    "final_draft_m",
    "t50_days",
    "t50_censored_at_days",
    "t50_censor_reason",
    "t90_days",
    "t90_censored_at_days",
    "t90_censor_reason",
    "t99_days",
    "t99_censored_at_days",
    "t99_censor_reason",
    "basal_loss_kg",
    "lateral_loss_kg",
    "surface_loss_kg",
    "flush_mass_kg",
    "calved_mass_kg",
    "mean_thermal_forcing_at_draft_degC",
    "minimum_raw_T_minus_Tf_at_draft_degC",
    "maximum_energy_residual_pct_latent",
    "final_energy_residual_pct_latent",
    "maximum_mass_residual_kg",
)


def threshold_crossing_days(
    time_days: np.ndarray,
    mass_kg: np.ndarray,
    remaining_fraction: float,
) -> float | None:
    """Interpolate the first time remaining mass reaches a chosen fraction."""
    times = np.asarray(time_days, dtype=np.float64)
    mass = np.asarray(mass_kg, dtype=np.float64)
    if times.ndim != 1 or mass.ndim != 1 or times.size != mass.size or times.size == 0:
        raise ValueError("time and mass must be nonempty one-dimensional arrays of equal size")
    if not 0.0 < remaining_fraction <= 1.0 or mass[0] <= 0.0:
        raise ValueError("invalid mass fraction or initial mass")
    target = mass[0] * remaining_fraction
    crossing = np.flatnonzero(mass <= target)
    if crossing.size == 0:
        return None
    index = int(crossing[0])
    if index == 0:
        return float(times[0])
    m0, m1 = float(mass[index - 1]), float(mass[index])
    t0, t1 = float(times[index - 1]), float(times[index])
    if abs(m0 - m1) < 1.0e-12:
        return t1
    return t0 + (m0 - target) * (t1 - t0) / (m0 - m1)


def read_extension_run(root: Path, entry: dict) -> dict:
    run_nc = root / entry["files"]["_run.nc"]["path"]
    with Dataset(run_nc, mode="r") as dataset:
        data = {name: read_nc_array(dataset, name, run_nc) for name in NC_FIELDS}

    record_counts = {len(values) for values in data.values()}
    if len(record_counts) != 1:
        raise ValueError(f"{run_nc}: inconsistent NetCDF record lengths")
    expected_seconds = int(entry["duration_seconds_requested"])
    dt_seconds = int(entry["dt_seconds"])
    if expected_seconds % dt_seconds != 0:
        raise ValueError(f"{run_nc}: requested duration is not aligned to dt")
    expected_records = expected_seconds // dt_seconds + 1
    status = entry["status"]
    if len(data["time"]) > expected_records or len(data["time"]) < 2:
        raise ValueError(f"{run_nc}: record count is outside the requested track interval")
    if status == "COMPLETE" and len(data["time"]) != expected_records:
        raise ValueError(f"{run_nc}: complete run does not cover its requested track endpoint")
    if data["time"][0] != 0.0 or data["time"][-1] > expected_seconds:
        raise ValueError(f"{run_nc}: invalid simulation time coverage")
    if np.any(np.diff(data["time"]) <= 0.0):
        raise ValueError(f"{run_nc}: time is not strictly increasing")

    raw_margin, thermal = thermal_forcing_at_draft(
        data["ocean_T_draft"], data["ocean_S_draft"], data["draft"]
    )
    data["time_days"] = data["time"] / 86400.0
    data["raw_margin"] = raw_margin
    data["thermal_forcing"] = thermal
    energy_path = root / entry["files"]["_energy.csv"]["path"]
    data["energy"] = read_energy(energy_path, len(data["time"]))
    if not np.allclose(data["energy"]["time_s"], data["time"], rtol=0.0, atol=1.0e-6):
        raise ValueError(f"{energy_path}: energy and NetCDF times differ")
    return data


def load_extension(manifest_path: Path) -> tuple[dict, dict]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("stage") != "13" or manifest.get("duration_mode") != "stage12_track_end":
        raise ValueError(f"{manifest_path}: not a Stage 13 track-end manifest")
    if manifest.get("control_gate_mode") != "long_horizon_scale_aware":
        raise ValueError(f"{manifest_path}: unexpected long-track control gate")
    if manifest.get("zero_control_gate") != "PASS":
        raise ValueError(f"{manifest_path}: full-track zero-control gate did not pass")

    cases = manifest["selected_cases"]
    offsets = tuple(float(value) for value in manifest["candidate_offsets_degC"])
    if set(offsets) != set(OFFSETS):
        raise ValueError(f"unexpected Stage 13 offset set: {offsets}")
    expected_keys = {(case, offset) for case in cases for offset in offsets}
    keyed_entries = {
        (entry["case"], float(entry["delta_t_degC"])): entry
        for entry in manifest["runs"]
    }
    if len(keyed_entries) != len(manifest["runs"]) or set(keyed_entries) != expected_keys:
        raise ValueError("track-end manifest entries do not match cases × offsets")

    data = {}
    curated = {}
    for key, entry in keyed_entries.items():
        if entry["status"] in OUTPUT_STATUSES:
            data[key] = read_extension_run(ROOT, entry)
            continue
        if (
            entry["status"] == "SHORT_RUN"
            and "_run.nc" in entry.get("files", {})
            and "_energy.csv" in entry.get("files", {})
        ):
            run = read_extension_run(ROOT, entry)
            if run["mass"][-1] <= NEAR_ZERO_MASS_FRACTION * run["mass"][0]:
                data[key] = run
                curated[key] = True

    controls = {}
    invariant_max_diffs = {name: 0.0 for name in INVARIANT_FIELDS}
    max_initial_offset_error = 0.0
    for case in cases:
        control_entry = keyed_entries[(case, 0.0)]
        if (
            control_entry["status"] != "COMPLETE"
            or not control_entry.get("control_comparison", {}).get("passed")
        ):
            raise ValueError(f"{case}: full-track zero-control comparison did not pass")
        controls[case] = data[(case, 0.0)]
        baseline = controls[case]
        for offset in offsets:
            if offset == 0.0 or (case, offset) not in data:
                continue
            current = data[(case, offset)]
            common = min(len(current["time"]), len(baseline["time"]))
            for name in INVARIANT_FIELDS:
                difference = float(
                    np.max(np.abs(current[name][:common] - baseline[name][:common]))
                )
                invariant_max_diffs[name] = max(invariant_max_diffs[name], difference)
            max_initial_offset_error = max(
                max_initial_offset_error,
                abs(float(current["ocean_T_draft"][0] - baseline["ocean_T_draft"][0] - offset)),
            )
    invariant_violations = {
        name: value for name, value in invariant_max_diffs.items() if value > 1.0e-12
    }
    if invariant_violations:
        raise ValueError(f"track-end invariant-field check failed: {invariant_violations}")
    if max_initial_offset_error > 2.0e-6:
        raise ValueError(f"initial temperature-offset check failed: {max_initial_offset_error}")

    qa = {
        "manifest_path": str(manifest_path.relative_to(ROOT)),
        "manifest_status": manifest["status"],
        "duration_mode": manifest["duration_mode"],
        "duration_days_by_case": manifest["duration_days_by_case"],
        "control_gate_mode": manifest.get("control_gate_mode"),
        "control_gate_tolerances": manifest.get("control_gate_tolerances"),
        "run_count": len(manifest["runs"]),
        "status_counts": {},
        "zero_control_gate": manifest["zero_control_gate"],
        "zero_control_comparisons_passed": sum(
            1 for entry in manifest["runs"]
            if float(entry["delta_t_degC"]) == 0.0
            and entry.get("control_comparison", {}).get("passed")
        ),
        "maximum_invariant_field_difference": invariant_max_diffs,
        "maximum_initial_temperature_offset_error_degC": max_initial_offset_error,
        "curated_near_zero_short_runs": [],
        "invalid_or_failed_runs": [],
        "artifacts_exist_and_match_manifest_size": True,
    }
    for entry in manifest["runs"]:
        status = entry["status"]
        key = (entry["case"], float(entry["delta_t_degC"]))
        qa["status_counts"][status] = qa["status_counts"].get(status, 0) + 1
        if key in curated:
            qa["curated_near_zero_short_runs"].append({
                "case": entry["case"],
                "delta_t_degC": entry["delta_t_degC"],
                "manifest_status": status,
                "analysis_status": "MELTED_OUT_CURATED",
                "final_mass_fraction": float(
                    data[key]["mass"][-1] / data[key]["mass"][0]
                ),
                "log": entry.get("log"),
            })
        elif status not in OUTPUT_STATUSES:
            qa["invalid_or_failed_runs"].append({
                "case": entry["case"],
                "delta_t_degC": entry["delta_t_degC"],
                "status": status,
                "early_stop": entry.get("early_stop"),
                "log": entry.get("log"),
            })
        for artifact in entry.get("files", {}).values():
            path = ROOT / artifact["path"]
            if not path.is_file() or path.stat().st_size != artifact["size_bytes"]:
                qa["artifacts_exist_and_match_manifest_size"] = False
                raise ValueError(f"track-end artifact missing or size mismatch: {path}")
    return manifest, {
        "entries": keyed_entries,
        "runs": data,
        "curated": curated,
        "controls": controls,
        "qa": qa,
    }


def censor_reason(entry: dict, curated: bool = False) -> str:
    if curated:
        return "MELTED_OUT_CURATED"
    if entry["status"] == "COMPLETE":
        return "TRACK_ENDPOINT"
    return entry.get("early_stop") or entry["status"]


def paired_index(control: dict, scenario_time_s: float, dt_seconds: int) -> int | None:
    index = int(round(scenario_time_s / dt_seconds))
    if index >= len(control["time"]):
        return None
    if abs(float(control["time"][index]) - scenario_time_s) > 1.0e-6:
        return None
    return index


def build_summary_rows(manifest: dict, data: dict) -> list[dict]:
    rows = []
    for entry in manifest["runs"]:
        case = entry["case"]
        offset = float(entry["delta_t_degC"])
        requested_days = float(entry["duration_days_requested"])
        key = (case, offset)
        curated = bool(data["curated"].get(key, False))
        analysis_status = "MELTED_OUT_CURATED" if curated else entry["status"]
        row = {
            "case": case,
            "year": entry["year"],
            "delta_t_degC": f"{offset:+.2f}",
            "status": entry["status"],
            "analysis_status": analysis_status,
            "early_stop": entry.get("early_stop") or "",
            "requested_track_end_days": f"{requested_days:.6f}",
            "actual_end_days": "",
            "records": "",
        }
        if key not in data["runs"]:
            row.update({name: "" for name in SUMMARY_FIELDS if name not in row})
            rows.append(row)
            continue

        scenario = data["runs"][key]
        control = data["controls"][case]
        mass = scenario["mass"]
        actual_end_days = float(scenario["time_days"][-1])
        common_idx = paired_index(
            control, float(scenario["time"][-1]), int(entry["dt_seconds"])
        )
        paired_mass_change = (
            float(mass[-1] - control["mass"][common_idx])
            if common_idx is not None else ""
        )
        row.update({
            "actual_end_days": f"{actual_end_days:.6f}",
            "records": len(mass),
            "final_mass_kg": float(mass[-1]),
            "mass_loss_pct": 100.0 * (mass[0] - mass[-1]) / mass[0],
            "paired_mass_change_at_same_time_kg": paired_mass_change,
            "final_draft_m": float(scenario["draft"][-1]),
            "basal_loss_kg": float(
                scenario["voxel_mass_loss_basal"][-1]
                - scenario["voxel_mass_loss_basal"][0]
            ),
            "lateral_loss_kg": float(
                scenario["voxel_mass_loss_lateral"][-1]
                - scenario["voxel_mass_loss_lateral"][0]
            ),
            "surface_loss_kg": float(
                scenario["voxel_mass_loss_surface"][-1]
                - scenario["voxel_mass_loss_surface"][0]
            ),
            "flush_mass_kg": float(
                scenario["voxel_mass_loss_flush"][-1]
                - scenario["voxel_mass_loss_flush"][0]
            ),
            "calved_mass_kg": float(
                scenario["calved_mass"][-1] - scenario["calved_mass"][0]
            ),
            "mean_thermal_forcing_at_draft_degC":
                float(np.mean(scenario["thermal_forcing"])),
            "minimum_raw_T_minus_Tf_at_draft_degC":
                float(np.min(scenario["raw_margin"])),
            "maximum_energy_residual_pct_latent":
                float(np.max(np.abs(scenario["energy"]["residual_pct_latent"]))),
            "final_energy_residual_pct_latent":
                float(scenario["energy"]["residual_pct_latent"][-1]),
            "maximum_mass_residual_kg":
                float(np.max(np.abs(scenario["energy"]["mass_residual_kg"]))),
        })
        for threshold_name, remaining_fraction in THRESHOLDS:
            crossing = threshold_crossing_days(
                scenario["time_days"], mass, remaining_fraction
            )
            row[f"{threshold_name}_days"] = (
                f"{crossing:.6f}" if crossing is not None else ""
            )
            row[f"{threshold_name}_censored_at_days"] = (
                "" if crossing is not None else f"{actual_end_days:.6f}"
            )
            row[f"{threshold_name}_censor_reason"] = (
                "" if crossing is not None else censor_reason(entry, curated)
            )
        rows.append(row)
    return rows


def invalid_note(manifest: dict, curated: dict) -> str:
    invalid = [
        entry for entry in manifest["runs"]
        if entry["status"] not in OUTPUT_STATUSES
        and (entry["case"], float(entry["delta_t_degC"])) not in curated
    ]
    if not invalid:
        return "All requested case/offset runs produced outputs."
    return (
        f"Excluded: {len(invalid)} invalid cooling cells "
        "(Tf guard); see summary CSV."
    )


def daily_mean(time_days: np.ndarray, values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Average hourly output within each calendar day for a readable curve."""
    days = np.floor(np.asarray(time_days, dtype=np.float64) + 1.0e-9).astype(int)
    unique_days = np.unique(days)
    means = np.asarray(
        [np.mean(np.asarray(values)[days == day]) for day in unique_days],
        dtype=np.float64,
    )
    return unique_days.astype(np.float64), means


def rolling_mean(values: np.ndarray, window: int) -> np.ndarray:
    """Centered running mean with edge padding for display smoothing."""
    values = np.asarray(values, dtype=np.float64)
    if window <= 1 or values.size < window:
        return values
    half = window // 2
    padded = np.pad(values, (half, half), mode="edge")
    kernel = np.ones(window, dtype=np.float64) / window
    return np.convolve(padded, kernel, mode="valid")


def plot_mass_curves(manifest: dict, data: dict, figure_dir: Path, note: str) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(14.0, 8.0), sharey=True)
    legend_handles = {}
    for panel, (case, ax) in enumerate(zip(manifest["selected_cases"], axes.ravel())):
        control = data["controls"][case]
        track_end = float(control["time_days"][-1])
        for offset in OFFSETS:
            run = data["runs"].get((case, offset))
            if run is None:
                continue
            days, daily_mass = daily_mean(run["time_days"], run["mass"])
            (line,) = ax.plot(
                days,
                rolling_mean(100.0 * daily_mass / run["mass"][0], 3),
                color=OFFSET_COLORS[offset],
                linewidth=1.5 if offset == 0.0 else 1.1,
                label="_nolegend_",
            )
            legend_handles.setdefault(offset, line)
            if run["time_days"][-1] < track_end - 1.0e-8:
                ax.plot(
                    run["time_days"][-1],
                    100.0 * run["mass"][-1] / run["mass"][0],
                    marker="x",
                    color=OFFSET_COLORS[offset],
                    linestyle="none",
                    label="_nolegend_",
                )
        ax.text(
            0.02, 0.96, f"({chr(ord('a') + panel)})",
            transform=ax.transAxes, va="top", fontsize=9, fontweight="bold",
        )
        ax.set_title(case.replace("_", " "), fontsize=9)
        ax.set_xlim(0.0, track_end * 1.02)
        ax.set_ylim(0.0, 101.0)
        ax.set_xticks(np.linspace(0.0, track_end, 5))
        ax.set_xticklabels([f"{tick:.0f}" for tick in np.linspace(0.0, track_end, 5)])
        ax.grid(alpha=0.22)
        ax.set_xlabel("days along prescribed track")
        ax.set_ylabel("remaining mass, % of initial")

    legend_offsets = [offset for offset in OFFSETS if offset in legend_handles]
    fig.legend(
        [legend_handles[offset] for offset in legend_offsets],
        [OFFSET_LABELS[offset] for offset in legend_offsets],
        loc="lower center",
        ncol=5,
        frameon=False,
        fontsize=8,
    )
    fig.text(0.5, 0.035, note, ha="center", fontsize=7.5)
    fig.subplots_adjust(left=0.09, right=0.99, top=0.92, bottom=0.20, hspace=0.26, wspace=0.18)
    fig.savefig(figure_dir / "mass_curves_track_end.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_threshold_times(manifest: dict, data: dict, figure_dir: Path, note: str) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(16.0, 5.4), sharey=True)
    case_positions = {case: index for index, case in enumerate(manifest["selected_cases"])}
    offset_jitter = {
        offset: position for offset, position in zip(OFFSETS, np.linspace(-0.20, 0.20, len(OFFSETS)))
    }
    offset_handles = {}
    censor_handle = None
    track_end_handle = None

    for threshold_index, (threshold_name, remaining_fraction) in enumerate(THRESHOLDS):
        ax = axes[threshold_index]
        for case in manifest["selected_cases"]:
            center = case_positions[case]
            track_end = float(data["controls"][case]["time_days"][-1])
            ax.plot(
                [center - 0.34, center + 0.34],
                [track_end, track_end],
                color="0.35",
                linewidth=0.9,
                linestyle="--",
                label="_nolegend_",
            )
            if track_end_handle is None:
                (track_end_handle,) = ax.plot(
                    [], [],
                    color="0.35",
                    linewidth=0.9,
                    linestyle="--",
                    label="actual track end",
                )
            for offset in OFFSETS:
                run = data["runs"].get((case, offset))
                if run is None:
                    continue
                crossing = threshold_crossing_days(
                    run["time_days"], run["mass"], remaining_fraction
                )
                reached = crossing is not None
                y_value = float(crossing) if reached else float(run["time_days"][-1])
                x_value = center + offset_jitter[offset]
                label = OFFSET_LABELS[offset] if offset not in offset_handles else "_nolegend_"
                (point,) = ax.plot(
                    [x_value],
                    [y_value],
                    marker="o" if reached else ">",
                    markerfacecolor=OFFSET_COLORS[offset] if reached else "none",
                    markeredgecolor=OFFSET_COLORS[offset],
                    color=OFFSET_COLORS[offset],
                    linestyle="none",
                    label=label,
                )
                offset_handles.setdefault(offset, point)
                if not reached and censor_handle is None:
                    (censor_handle,) = ax.plot(
                        [], [],
                        marker=">",
                        markerfacecolor="none",
                        markeredgecolor="0.25",
                        color="0.25",
                        linestyle="none",
                        label="not reached (at stop)",
                    )

        ax.set_title(f"{threshold_name}: {100.0 * (1.0 - remaining_fraction):.0f}% mass lost")
        ax.set_xticks(
            list(case_positions.values()),
            [case.replace("_", " ") for case in manifest["selected_cases"]],
            rotation=25,
            ha="right",
        )
        ax.grid(axis="y", alpha=0.22)
        ax.set_xlabel("case")
        ax.set_ylim(bottom=0)
        if threshold_index == 0:
            ax.set_ylabel("days from start")

    handles = [offset_handles[offset] for offset in OFFSETS if offset in offset_handles]
    labels = [OFFSET_LABELS[offset] for offset in OFFSETS if offset in offset_handles]
    if censor_handle is not None:
        handles.append(censor_handle)
        labels.append("not reached (at stop)")
    if track_end_handle is not None:
        handles.append(track_end_handle)
        labels.append("actual track end")
    fig.legend(
        handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.075),
        ncol=7, frameon=False, fontsize=8,
    )
    fig.text(
        0.5, 0.018,
        f"{note}  Circles = threshold reached; triangles = not reached and plotted at the stop.",
        ha="center", fontsize=7.5,
    )
    fig.subplots_adjust(left=0.07, right=0.99, top=0.88, bottom=0.27, wspace=0.16)
    fig.savefig(figure_dir / "lifetime_thresholds_track_end.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def write_summary(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--figure-dir", type=Path, default=DEFAULT_FIGURE_DIR)
    parser.add_argument("--evidence-dir", type=Path, default=DEFAULT_EVIDENCE_DIR)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    manifest_path = args.manifest if args.manifest.is_absolute() else ROOT / args.manifest
    figure_dir = args.figure_dir if args.figure_dir.is_absolute() else ROOT / args.figure_dir
    evidence_dir = args.evidence_dir if args.evidence_dir.is_absolute() else ROOT / args.evidence_dir
    outputs = (
        figure_dir / "mass_curves_track_end.png",
        figure_dir / "lifetime_thresholds_track_end.png",
        figure_dir / "NZ_A_2020_track_end_phi_3d_comparison.png",
        figure_dir / "NZ_A_2020_track_end_temperature_3d_comparison.png",
        evidence_dir / "stage13_track_end_summary.csv",
        evidence_dir / "stage13_track_end_qa.json",
        evidence_dir / "stage13_track_end_provenance.json",
    )
    existing = [path for path in outputs if path.exists()]
    if existing and not args.overwrite:
        raise SystemExit("refusing to overwrite existing track-end analysis artifacts")

    manifest, data = load_extension(manifest_path)
    rows = build_summary_rows(manifest, data)
    figure_dir.mkdir(parents=True, exist_ok=True)
    evidence_dir.mkdir(parents=True, exist_ok=True)
    write_summary(evidence_dir / "stage13_track_end_summary.csv", rows)
    (evidence_dir / "stage13_track_end_qa.json").write_text(
        json.dumps(data["qa"], indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    provenance = {
        "manifest_path": str(manifest_path.relative_to(ROOT)),
        "manifest_sha256": sha256_file(manifest_path),
        "source_commit": manifest["source_commit"],
        "executable_sha256": manifest["executable_sha256"],
        "duration_mode": manifest["duration_mode"],
        "duration_seconds_by_case": manifest["duration_seconds_by_case"],
        "control_gate_mode": manifest.get("control_gate_mode"),
        "control_gate_tolerances": manifest.get("control_gate_tolerances"),
        "status_counts": data["qa"]["status_counts"],
        "runs": [
            {
                "case": entry["case"],
                "delta_t_degC": entry["delta_t_degC"],
                "status": entry["status"],
                "summary": entry.get("summary"),
                "artifact_sha256": {
                    name: item["sha256"]
                    for name, item in entry.get("files", {}).items()
                },
            }
            for entry in manifest["runs"]
        ],
    }
    (evidence_dir / "stage13_track_end_provenance.json").write_text(
        json.dumps(provenance, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    note = invalid_note(manifest, data["curated"])
    plot_mass_curves(manifest, data, figure_dir, note)
    plot_threshold_times(manifest, data, figure_dir, note)
    plot_voxel_comparison(
        manifest,
        data,
        figure_dir,
        case="NZ_A_2020",
        offsets=(-0.10, 0.0, 0.10),
        prefix="NZ_A_2020_track_end",
    )
    print(f"manifest status: {manifest['status']}")
    print(f"run statuses: {data['qa']['status_counts']}")
    print(f"summary: {evidence_dir / 'stage13_track_end_summary.csv'}")
    print(f"figures: {figure_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
