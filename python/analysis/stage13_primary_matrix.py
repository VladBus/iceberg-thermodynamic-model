#!/usr/bin/env python3
"""Manifest-driven summary and figures for the Stage 13 primary matrix.

The analysis follows only run paths registered in the selected Stage 13
manifest. Invalid cooling runs remain in the summary table without fabricated
NetCDF diagnostics. Temperature forcing at draft is recomputed with the
implemented EOS-80 freezing-point relation and the output salinity mass
fraction/depth.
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
from matplotlib import cm, colors
import numpy as np
from netCDF4 import Dataset

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MANIFEST = Path("data/validation/stage13/primary_30d_v2/run_manifest.json")
DEFAULT_FIGURE_DIR = Path("docs/wiki/stages/stage13/figures/primary_30d")
DEFAULT_EVIDENCE_DIR = Path("docs/wiki/stages/stage13/evidence")
VOXEL_COMPARISON_CASE = "NZ_A_2024"
VOXEL_COMPARISON_OFFSETS = (-0.10, 0.0, 0.10)

OFFSETS = (-0.10, -0.05, 0.0, 0.05, 0.10)
OFFSET_COLORS = {
    -0.10: "#2166ac",
    -0.05: "#67a9cf",
    0.0: "#303030",
    0.05: "#f4a582",
    0.10: "#b2182b",
}
OFFSET_LABELS = {offset: f"{offset:+.2f} °C" for offset in OFFSETS}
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
ENERGY_FIELDS = (
    "time_s",
    "mass_residual_kg",
    "residual_J",
    "residual_pct_latent",
)
INVARIANT_FIELDS = (
    "time",
    "latitude",
    "longitude",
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
    "early_stop",
    "records",
    "final_mass_kg",
    "mass_loss_pct",
    "paired_mass_retained_kg",
    "final_draft_m",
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
    "maximum_track_departure_deg",
)


def freezing_point(salinity_mass: np.ndarray, depth_m: np.ndarray) -> np.ndarray:
    """Mirror ``iceberg_types::ocean_freezing_point`` for output diagnostics."""
    salinity_psu = np.asarray(salinity_mass, dtype=np.float64) * 1000.0
    depth = np.asarray(depth_m, dtype=np.float64)
    pressure_dbar = 1028.0 * 9.80665 * depth / 1.0e4
    return (
        (-0.0575 + 1.710523e-3 * np.sqrt(salinity_psu)
         - 2.154996e-4 * salinity_psu) * salinity_psu
        - 7.53e-4 * pressure_dbar
    )


def thermal_forcing_at_draft(
    temperature_c: np.ndarray,
    salinity_mass: np.ndarray,
    depth_m: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Return raw ``T-Tf`` and its nonnegative melt-forcing diagnostic."""
    raw_margin = np.asarray(temperature_c, dtype=np.float64) - freezing_point(
        salinity_mass, depth_m
    )
    return raw_margin, np.maximum(raw_margin, 0.0)


def read_nc_array(dataset: Dataset, name: str, path: Path) -> np.ndarray:
    raw = np.ma.asarray(dataset.variables[name][:])
    if np.any(np.ma.getmaskarray(raw)):
        raise ValueError(f"{path}: masked samples in {name}")
    values = np.asarray(raw, dtype=np.float64)
    if not np.all(np.isfinite(values)):
        raise ValueError(f"{path}: non-finite samples in {name}")
    return values


def read_run(root: Path, entry: dict) -> dict:
    nc_path = root / entry["files"]["_run.nc"]["path"]
    with Dataset(nc_path, mode="r") as dataset:
        data = {name: read_nc_array(dataset, name, nc_path) for name in NC_FIELDS}

    record_counts = {len(values) for values in data.values()}
    if len(record_counts) != 1:
        raise ValueError(f"{nc_path}: inconsistent NetCDF record lengths")
    expected_records = entry["duration_days_requested"] * 86400 // entry["dt_seconds"] + 1
    if len(data["time"]) != expected_records:
        raise ValueError(
            f"{nc_path}: {len(data['time'])} records, expected {expected_records}"
        )
    expected_end = entry["duration_days_requested"] * 86400
    if data["time"][0] != 0.0 or data["time"][-1] != expected_end:
        raise ValueError(f"{nc_path}: unexpected simulation time coverage")

    raw_margin, thermal_forcing = thermal_forcing_at_draft(
        data["ocean_T_draft"], data["ocean_S_draft"], data["draft"]
    )
    data["time_days"] = data["time"] / 86400.0
    data["raw_margin"] = raw_margin
    data["thermal_forcing"] = thermal_forcing
    data["energy"] = read_energy(root / entry["files"]["_energy.csv"]["path"], expected_records)
    return data


def read_energy(path: Path, expected_records: int) -> dict[str, np.ndarray]:
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != expected_records:
        raise ValueError(f"{path}: {len(rows)} rows, expected {expected_records}")
    result = {
        name: np.asarray([float(row[name]) for row in rows], dtype=np.float64)
        for name in ENERGY_FIELDS
    }
    if any(not np.all(np.isfinite(values)) for values in result.values()):
        raise ValueError(f"{path}: non-finite energy diagnostics")
    return result


def load_matrix(manifest_path: Path) -> tuple[dict, dict]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("stage") != "13":
        raise ValueError(f"{manifest_path}: not a Stage 13 manifest")
    if manifest.get("zero_control_gate") != "PASS":
        raise ValueError(f"{manifest_path}: zero-control gate did not pass")

    cases = manifest["selected_cases"]
    offsets = tuple(float(value) for value in manifest["candidate_offsets_degC"])
    if set(offsets) != set(OFFSETS):
        raise ValueError(f"unexpected Stage 13 offset set: {offsets}")
    expected_keys = {(case, offset) for case in cases for offset in offsets}
    entries = manifest["runs"]
    keyed_entries = {
        (entry["case"], float(entry["delta_t_degC"])): entry for entry in entries
    }
    if len(keyed_entries) != len(entries) or set(keyed_entries) != expected_keys:
        raise ValueError("manifest run entries do not match selected cases × offsets")

    root = ROOT
    data = {}
    for key, entry in keyed_entries.items():
        if entry["status"] != "COMPLETE":
            continue
        data[key] = read_run(root, entry)

    controls = {}
    invariant_max_diffs = {name: 0.0 for name in INVARIANT_FIELDS}
    max_initial_temperature_offset_error = 0.0
    for case in cases:
        control_key = (case, 0.0)
        control_entry = keyed_entries[control_key]
        comparison = control_entry.get("control_comparison", {})
        if control_entry["status"] != "COMPLETE" or not comparison.get("passed"):
            raise ValueError(f"{case}: zero-offset reproduction gate failed")
        controls[case] = data[control_key]

        for offset in offsets:
            if offset == 0.0:
                continue
            key = (case, offset)
            if key not in data:
                continue
            current = data[key]
            baseline = controls[case]
            for name in INVARIANT_FIELDS:
                difference = float(np.max(np.abs(current[name] - baseline[name])))
                invariant_max_diffs[name] = max(invariant_max_diffs[name], difference)
            temperature_error = float(
                current["ocean_T_draft"][0] - baseline["ocean_T_draft"][0] - offset
            )
            max_initial_temperature_offset_error = max(
                max_initial_temperature_offset_error, abs(temperature_error)
            )

    invariant_violations = {
        name: value for name, value in invariant_max_diffs.items() if value > 1.0e-12
    }
    if invariant_violations:
        raise ValueError(f"fixed-track/invariant forcing check failed: {invariant_violations}")
    if max_initial_temperature_offset_error > 2.0e-6:
        raise ValueError(
            "initial at-draft temperature does not match the requested offset: "
            f"{max_initial_temperature_offset_error} °C"
        )

    qa = {
        "manifest": str(manifest_path.relative_to(ROOT)),
        "manifest_status": manifest["status"],
        "duration_days": manifest["duration_days"],
        "dt_seconds": manifest["dt_seconds"],
        "run_count": len(entries),
        "status_counts": {},
        "zero_control_gate": manifest["zero_control_gate"],
        "control_comparisons_passed": sum(
            1 for entry in entries
            if float(entry["delta_t_degC"]) == 0.0
            and entry.get("control_comparison", {}).get("passed")
        ),
        "maximum_invariant_field_difference": invariant_max_diffs,
        "maximum_initial_temperature_offset_error_degC":
            max_initial_temperature_offset_error,
        "invalid_runs": [],
        "manifest_artifacts_exist_and_match_size": True,
    }
    for entry in entries:
        status = entry["status"]
        qa["status_counts"][status] = qa["status_counts"].get(status, 0) + 1
        if status != "COMPLETE":
            qa["invalid_runs"].append({
                "case": entry["case"],
                "delta_t_degC": entry["delta_t_degC"],
                "status": status,
                "early_stop": entry.get("early_stop"),
                "log": entry.get("log"),
            })
        for artifact in entry.get("files", {}).values():
            path = root / artifact["path"]
            if not path.is_file() or path.stat().st_size != artifact["size_bytes"]:
                qa["manifest_artifacts_exist_and_match_size"] = False
                raise ValueError(
                    f"manifest artifact missing or size mismatch: {path}"
                )
    return manifest, {
        "runs": data,
        "controls": controls,
        "entries": keyed_entries,
        "qa": qa,
    }


def make_summary_rows(manifest: dict, data: dict) -> list[dict]:
    rows = []
    for entry in manifest["runs"]:
        case = entry["case"]
        offset = float(entry["delta_t_degC"])
        row = {
            "case": case,
            "year": entry["year"],
            "delta_t_degC": f"{offset:+.2f}",
            "status": entry["status"],
            "early_stop": entry.get("early_stop") or "",
            "records": "",
        }
        if entry["status"] == "COMPLETE":
            result = data["runs"][(case, offset)]
            control = data["controls"][case]
            mass = result["mass"]
            metrics = {
                "records": len(mass),
                "final_mass_kg": mass[-1],
                "mass_loss_pct": 100.0 * (mass[0] - mass[-1]) / mass[0],
                "paired_mass_retained_kg": mass[-1] - control["mass"][-1],
                "final_draft_m": result["draft"][-1],
                "basal_loss_kg":
                    result["voxel_mass_loss_basal"][-1]
                    - result["voxel_mass_loss_basal"][0],
                "lateral_loss_kg":
                    result["voxel_mass_loss_lateral"][-1]
                    - result["voxel_mass_loss_lateral"][0],
                "surface_loss_kg":
                    result["voxel_mass_loss_surface"][-1]
                    - result["voxel_mass_loss_surface"][0],
                "flush_mass_kg":
                    result["voxel_mass_loss_flush"][-1]
                    - result["voxel_mass_loss_flush"][0],
                "calved_mass_kg":
                    result["calved_mass"][-1] - result["calved_mass"][0],
                "mean_thermal_forcing_at_draft_degC":
                    np.mean(result["thermal_forcing"]),
                "minimum_raw_T_minus_Tf_at_draft_degC":
                    np.min(result["raw_margin"]),
                "maximum_energy_residual_pct_latent":
                    np.max(np.abs(result["energy"]["residual_pct_latent"])),
                "final_energy_residual_pct_latent":
                    result["energy"]["residual_pct_latent"][-1],
                "maximum_mass_residual_kg":
                    np.max(np.abs(result["energy"]["mass_residual_kg"])),
                "maximum_track_departure_deg": max(
                    float(np.max(np.abs(result[name] - control[name])))
                    for name in ("latitude", "longitude")
                ),
            }
            row.update(metrics)
        else:
            row.update({name: "" for name in SUMMARY_FIELDS if name not in row})
        rows.append(row)
    return rows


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


def write_curated_provenance(
    evidence_dir: Path,
    manifest_path: Path,
    manifest: dict,
) -> Path:
    """Keep a compact, tracked provenance extract beside curated evidence."""
    supplement_path = manifest_path.parent / "provenance_supplement.json"
    supplement = (
        json.loads(supplement_path.read_text(encoding="utf-8"))
        if supplement_path.is_file()
        else None
    )
    run_records = []
    for entry in manifest["runs"]:
        run_records.append({
            "case": entry["case"],
            "year": entry["year"],
            "delta_t_degC": entry["delta_t_degC"],
            "status": entry["status"],
            "early_stop": entry.get("early_stop"),
            "returncode": entry.get("returncode"),
            "simulated_seconds": (
                entry.get("summary", {}).get("simulated_seconds")
                if entry.get("summary") else None
            ),
            "summary": entry.get("summary"),
            "trajectory_sha256": entry.get("trajectory", {}).get("output_sha256"),
            "control_comparison": entry.get("control_comparison"),
            "artifacts": {
                name: {
                    "size_bytes": artifact.get("size_bytes"),
                    "sha256": artifact.get("sha256"),
                }
                for name, artifact in entry.get("files", {}).items()
            },
        })

    record = {
        "stage": manifest["stage"],
        "study": manifest["study"],
        "arm": manifest["arm"],
        "status": manifest["status"],
        "canonical_batch": manifest_path.parent.name,
        "canonical_run_manifest_path_local": str(manifest_path.relative_to(ROOT)),
        "canonical_run_manifest_sha256": sha256_file(manifest_path),
        "source_commit": manifest["source_commit"],
        "worktree_changes_present": manifest["worktree_changes_present"],
        "executable_sha256": manifest["executable_sha256"],
        "duration_days": manifest["duration_days"],
        "dt_seconds": manifest["dt_seconds"],
        "candidate_offsets_degC": manifest["candidate_offsets_degC"],
        "selected_cases": manifest["selected_cases"],
        "zero_control_gate": manifest["zero_control_gate"],
        "report_analysis_script_sha256": sha256_file(
            ROOT / "python/analysis/stage13_primary_matrix.py"
        ),
        "runs": run_records,
        "post_run_provenance_supplement": (
            {
                "path_local": str(supplement_path.relative_to(ROOT)),
                "sha256": sha256_file(supplement_path),
                "input_files": supplement["input_files"],
                "trajectory_files": supplement["trajectory_files"],
                "duplicate_batch_v1": supplement["duplicate_batch_v1"],
                "output_artifact_verification":
                    supplement["output_artifact_verification"],
                "source_file_sha256_at_audit":
                    supplement["source_file_sha256_at_audit"],
            }
            if supplement else None
        ),
        "checksum_note": (
            "Output SHA-256 values are copied from the original execution "
            "manifest; the post-run supplement records which files were "
            "rehashed and which snapshot hashes were cross-compared."
        ),
    }
    out = evidence_dir / "stage13_primary_30d_provenance.json"
    out.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


def plot_mass_curves(
    manifest: dict,
    data: dict,
    figure_dir: Path,
    invalid_note: str,
) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(13.2, 7.8), sharex=True, sharey=True)
    legend_handles = {}
    for index, (case, ax) in enumerate(zip(manifest["selected_cases"], axes.ravel())):
        for offset in OFFSETS:
            run = data["runs"].get((case, offset))
            if run is None:
                continue
            (line,) = ax.plot(
                run["time_days"],
                100.0 * run["mass"] / run["mass"][0],
                color=OFFSET_COLORS[offset],
                linewidth=1.5 if offset == 0.0 else 1.2,
                label="_nolegend_",
            )
            legend_handles.setdefault(offset, line)
        ax.text(
            0.02, 0.96, f"({chr(ord('a') + index)})",
            transform=ax.transAxes, va="top", fontsize=9, fontweight="bold",
        )
        ax.set_title(case.replace("_", " "), fontsize=9)
        ax.set_xlim(0, 30)
        ax.set_ylim(45, 101)
        ax.set_xticks([0, 5, 10, 15, 20, 25, 30])
        ax.grid(alpha=0.22)
        ax.set_xlabel("days")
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
    fig.text(0.5, 0.035, invalid_note, ha="center", fontsize=7.5)
    fig.subplots_adjust(left=0.09, right=0.99, top=0.92, bottom=0.20, hspace=0.25, wspace=0.18)
    fig.savefig(figure_dir / "mass_curves_30d.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_paired_mass_response(
    manifest: dict,
    data: dict,
    figure_dir: Path,
    invalid_note: str,
) -> None:
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    x_values = np.asarray(OFFSETS, dtype=np.float64)
    for case in manifest["selected_cases"]:
        control = data["controls"][case]
        y_values = []
        for offset in OFFSETS:
            result = data["runs"].get((case, offset))
            y_values.append(
                0.0 if offset == 0.0
                else (result["mass"][-1] - control["mass"][-1]) / 1.0e6
                if result is not None
                else np.nan
            )
        ax.plot(x_values, y_values, marker="o", linewidth=1.3, label=case.replace("_", " "))
    ax.axhline(0.0, color="0.35", linewidth=0.8, linestyle="--")
    ax.axvline(0.0, color="0.65", linewidth=0.8, linestyle=":")
    ax.set(
        xlabel="uniform ocean-temperature offset, ΔT [°C]",
        ylabel="day-30 mass change vs zero control [Mt]\n(positive = more mass retained)",
        xlim=(-0.115, 0.115),
    )
    ax.set_xticks(OFFSETS, [f"{value:+.2f}" for value in OFFSETS])
    ax.grid(alpha=0.22)
    ax.legend(fontsize=7.5, ncol=2, frameon=False)
    fig.text(0.5, 0.015, invalid_note, ha="center", fontsize=7.5)
    fig.subplots_adjust(left=0.13, right=0.98, bottom=0.25, top=0.97)
    fig.savefig(figure_dir / "paired_mass_response_30d.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_thermal_forcing(
    manifest: dict,
    data: dict,
    figure_dir: Path,
    invalid_note: str,
) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(13.2, 7.8), sharex=True, sharey=True)
    legend_handles = {}
    for index, (case, ax) in enumerate(zip(manifest["selected_cases"], axes.ravel())):
        for offset in OFFSETS:
            run = data["runs"].get((case, offset))
            if run is None:
                continue
            (line,) = ax.plot(
                run["time_days"],
                run["thermal_forcing"],
                color=OFFSET_COLORS[offset],
                linewidth=1.5 if offset == 0.0 else 1.1,
                label="_nolegend_",
            )
            legend_handles.setdefault(offset, line)
        ax.text(
            0.02, 0.96, f"({chr(ord('a') + index)})",
            transform=ax.transAxes, va="top", fontsize=9, fontweight="bold",
        )
        ax.set_title(case.replace("_", " "), fontsize=9)
        ax.set_xlim(0, 30)
        ax.set_xticks([0, 5, 10, 15, 20, 25, 30])
        ax.grid(alpha=0.22)
        ax.set_xlabel("days")
        ax.set_ylabel("at-draft thermal forcing, °C")
    legend_offsets = [offset for offset in OFFSETS if offset in legend_handles]
    fig.legend(
        [legend_handles[offset] for offset in legend_offsets],
        [OFFSET_LABELS[offset] for offset in legend_offsets],
        loc="lower center",
        ncol=5,
        frameon=False,
        fontsize=8,
    )
    fig.text(0.5, 0.035, f"{invalid_note}  Thermal forcing = max(Tw − Tf(S, draft), 0).",
             ha="center", fontsize=7.5)
    fig.subplots_adjust(left=0.09, right=0.99, top=0.92, bottom=0.20, hspace=0.25, wspace=0.18)
    fig.savefig(figure_dir / "thermal_forcing_at_draft_30d.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_component_response(
    manifest: dict,
    data: dict,
    figure_dir: Path,
    invalid_note: str,
) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(13.2, 7.8), sharex=True, sharey=True)
    x_values = np.asarray(OFFSETS, dtype=np.float64)
    component_info = (
        ("basal", "voxel_mass_loss_basal", "#2166ac", "-"),
        ("lateral", "voxel_mass_loss_lateral", "#d95f02", "--"),
    )
    seen_labels = set()
    for index, (case, ax) in enumerate(zip(manifest["selected_cases"], axes.ravel())):
        control = data["controls"][case]
        for label, field, color, linestyle in component_info:
            base_loss = control[field][-1] - control[field][0]
            values = []
            for offset in OFFSETS:
                run = data["runs"].get((case, offset))
                if run is None:
                    values.append(np.nan)
                else:
                    loss = run[field][-1] - run[field][0]
                    values.append((loss - base_loss) / 1.0e6)
            legend_label = label if label not in seen_labels else "_nolegend_"
            ax.plot(
                x_values, values, color=color, linestyle=linestyle, marker="o",
                linewidth=1.25, markersize=3.5, label=legend_label,
            )
            seen_labels.add(label)
        ax.axhline(0.0, color="0.4", linewidth=0.7)
        ax.text(
            0.02, 0.96, f"({chr(ord('a') + index)})",
            transform=ax.transAxes, va="top", fontsize=9, fontweight="bold",
        )
        ax.set_title(case.replace("_", " "), fontsize=9)
        ax.set_xlim(-0.115, 0.115)
        ax.set_xticks(OFFSETS, [f"{value:+.2f}" for value in OFFSETS])
        ax.grid(alpha=0.22)
        ax.set_xlabel("ΔT [°C]")
        ax.set_ylabel("change in cumulative melt vs control, Mt")
    fig.legend(loc="lower center", ncol=2, frameon=False, fontsize=8)
    fig.text(0.5, 0.035, invalid_note, ha="center", fontsize=7.5)
    fig.subplots_adjust(left=0.09, right=0.99, top=0.92, bottom=0.20, hspace=0.25, wspace=0.18)
    fig.savefig(figure_dir / "melt_components_response_30d.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_energy_residual(
    manifest: dict,
    data: dict,
    figure_dir: Path,
    invalid_note: str,
) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(13.2, 7.8), sharex=True, sharey=True)
    for index, (case, ax) in enumerate(zip(manifest["selected_cases"], axes.ravel())):
        values = []
        for offset in OFFSETS:
            run = data["runs"].get((case, offset))
            values.append(
                np.nan if run is None
                else np.max(np.abs(run["energy"]["residual_pct_latent"]))
            )
        ax.plot(
            OFFSETS, values, color="#6a3d9a", marker="o", linewidth=1.3,
        )
        ax.text(
            0.02, 0.96, f"({chr(ord('a') + index)})",
            transform=ax.transAxes, va="top", fontsize=9, fontweight="bold",
        )
        ax.set_title(case.replace("_", " "), fontsize=9)
        ax.set_xlim(-0.115, 0.115)
        ax.set_xticks(OFFSETS, [f"{value:+.2f}" for value in OFFSETS])
        ax.grid(alpha=0.22)
        ax.set_xlabel("ΔT [°C]")
        ax.set_ylabel("max |energy residual|, % latent")
    fig.text(0.5, 0.035, invalid_note, ha="center", fontsize=7.5)
    fig.subplots_adjust(left=0.09, right=0.99, top=0.92, bottom=0.14, hspace=0.25, wspace=0.18)
    fig.savefig(figure_dir / "energy_residual_30d.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def block_average(array: np.ndarray, target: int = 24) -> np.ndarray:
    """Block-average a 3-D field to a bounded visualization grid."""
    values = np.asarray(array, dtype=np.float64)
    if values.ndim != 3 or target <= 0:
        raise ValueError("block_average requires a 3-D array and positive target")
    factors = tuple(max(1, (size + target - 1) // target) for size in values.shape)
    padding = tuple((0, (-size) % factor) for size, factor in zip(values.shape, factors))
    if any(right for _, right in padding):
        values = np.pad(values, padding, mode="edge")
    nz, ny, nx = values.shape
    fz, fy, fx = factors
    return values.reshape(nz // fz, fz, ny // fy, fy, nx // fx, fx).mean((1, 3, 5))


def boundary_surface(solid: np.ndarray) -> np.ndarray:
    """Return solid voxels on the exterior six-neighbour surface."""
    mask = np.asarray(solid, dtype=bool)
    if mask.ndim != 3:
        raise ValueError("boundary_surface requires a 3-D mask")
    interior = np.zeros_like(mask)
    if min(mask.shape) > 2:
        interior[1:-1, 1:-1, 1:-1] = (
            mask[1:-1, 1:-1, 1:-1]
            & mask[:-2, 1:-1, 1:-1]
            & mask[2:, 1:-1, 1:-1]
            & mask[1:-1, :-2, 1:-1]
            & mask[1:-1, 2:, 1:-1]
            & mask[1:-1, 1:-1, :-2]
            & mask[1:-1, 1:-1, 2:]
        )
    return mask & ~interior


def read_voxel_snapshot(path: Path, index: int) -> tuple[float, np.ndarray, np.ndarray, float]:
    with Dataset(path, mode="r") as dataset:
        time_s = float(dataset.variables["time"][index])
        phi_raw = np.ma.asarray(dataset.variables["phi"][index])
        temperature_raw = np.ma.asarray(dataset.variables["T"][index])
        mass = float(dataset.variables["mass"][index])
        if np.any(np.ma.getmaskarray(phi_raw)) or np.any(
            np.ma.getmaskarray(temperature_raw)
        ):
            raise ValueError(f"{path}: masked voxel snapshot")
        phi = np.asarray(phi_raw, dtype=np.float64)
        temperature = np.asarray(temperature_raw, dtype=np.float64)
    if not np.all(np.isfinite(phi)) or not np.all(np.isfinite(temperature)):
        raise ValueError(f"{path}: non-finite voxel snapshot")
    return time_s / 86400.0, phi, temperature, mass


def plot_voxel_comparison(
    manifest: dict,
    data: dict,
    figure_dir: Path,
    *,
    case: str = VOXEL_COMPARISON_CASE,
    offsets: tuple[float, ...] = VOXEL_COMPARISON_OFFSETS,
    prefix: str | None = None,
) -> None:
    """Render a matched 3-D snapshot comparison for a fully valid case triplet."""
    if case not in manifest["selected_cases"]:
        return
    keys = [(case, offset) for offset in offsets]
    if any(key not in data["runs"] for key in keys):
        return
    entries = [data["entries"][key] for key in keys]
    paths = [
        ROOT / entry["files"]["_voxel.nc"]["path"]
        for entry in entries
    ]

    snapshot_times = []
    for path in paths:
        with Dataset(path, mode="r") as dataset:
            snapshot_times.append(np.asarray(dataset.variables["time"][:], dtype=np.float64) / 86400.0)
    if any(
        times.shape != snapshot_times[0].shape
        or np.max(np.abs(times - snapshot_times[0])) > 1.0e-9
        for times in snapshot_times[1:]
    ):
        raise ValueError("voxel snapshot times differ across the comparison offsets")

    rows = len(snapshot_times[0])
    columns = len(offsets)
    fig_phi = plt.figure(figsize=(15.2, 4.2 * rows))
    fig_temp = plt.figure(figsize=(15.2, 4.2 * rows))
    axes_phi = []
    axes_temp = []

    for row in range(rows):
        row_phi = []
        row_temp = []
        for col, (offset, path) in enumerate(zip(offsets, paths)):
            day, phi_raw, temperature_raw, mass = read_voxel_snapshot(path, row)
            phi = block_average(phi_raw, target=24)
            temperature = block_average(phi_raw * temperature_raw, target=24) / np.maximum(phi, 1.0e-6)
            phi_xyz = phi.transpose(2, 1, 0)
            temperature_xyz = temperature.transpose(2, 1, 0)
            solid = phi_xyz > 0.01
            surface = boundary_surface(solid)

            ax_phi = fig_phi.add_subplot(rows, columns, row * columns + col + 1, projection="3d")
            ax_phi.voxels(
                solid,
                facecolors=cm.Blues(0.25 + 0.75 * phi_xyz),
                edgecolor="none",
            )
            ax_temp = fig_temp.add_subplot(rows, columns, row * columns + col + 1, projection="3d")
            ax_temp.voxels(
                surface,
                facecolors=cm.YlOrRd(colors.Normalize(-10.0, 0.0)(temperature_xyz)),
                edgecolor="none",
            )
            for ax in (ax_phi, ax_temp):
                nz, ny, nx = solid.shape
                ax.set_xlim(0, nx)
                ax.set_ylim(0, ny)
                ax.set_zlim(0, nz)
                ax.set_box_aspect((1, 1, 1))
                ax.view_init(elev=22, azim=-60)
                ax.set_xticks(np.linspace(0, nx, 3))
                ax.set_yticks(np.linspace(0, ny, 3))
                ax.set_zticks(np.linspace(0, nz, 3))
                ax.set_xticklabels(("0", "50", "100"), fontsize=7)
                ax.set_yticklabels(("0", "50", "100"), fontsize=7)
                ax.set_zticklabels(("0", "50", "100"), fontsize=7)
                ax.set_xlabel("x, m", fontsize=8)
                ax.set_ylabel("y, m", fontsize=8)
                ax.set_zlabel("z, m", fontsize=8)
                ax.text2D(
                    0.02, 0.94, f"day {day:.1f} · {100.0 * mass / data['runs'][keys[col]]['mass'][0]:.1f}% m₀",
                    transform=ax.transAxes, fontsize=8, va="top",
                )
                if row == 0:
                    ax.set_title(f"ΔT = {offset:+.2f} °C", fontsize=9, pad=2)
            row_phi.append(ax_phi)
            row_temp.append(ax_temp)
        axes_phi.append(row_phi)
        axes_temp.append(row_temp)

    title_case = case.replace("_", " ")
    fig_phi.suptitle(
        f"{title_case}: ice fraction on matched snapshots",
        fontsize=12,
        y=0.995,
    )
    fig_temp.suptitle(
        f"{title_case}: ice-surface temperature on matched snapshots",
        fontsize=12,
        y=0.995,
    )
    fig_phi.subplots_adjust(left=0.02, right=0.87, top=0.94, bottom=0.02, wspace=0.0, hspace=0.08)
    fig_temp.subplots_adjust(left=0.02, right=0.87, top=0.94, bottom=0.02, wspace=0.0, hspace=0.08)
    phi_cax = fig_phi.add_axes([0.91, 0.20, 0.016, 0.62])
    temp_cax = fig_temp.add_axes([0.91, 0.20, 0.016, 0.62])
    fig_phi.colorbar(
        cm.ScalarMappable(norm=colors.Normalize(0.0, 1.0), cmap=cm.Blues),
        cax=phi_cax,
        label="φ, fraction",
    )
    fig_temp.colorbar(
        cm.ScalarMappable(norm=colors.Normalize(-10.0, 0.0), cmap=cm.YlOrRd),
        cax=temp_cax,
        label="T, °C",
    )
    prefix_name = prefix or case
    fig_phi.savefig(
        figure_dir / f"{prefix_name}_phi_3d_comparison.png",
        dpi=160,
        bbox_inches="tight",
    )
    fig_temp.savefig(
        figure_dir / f"{prefix_name}_temperature_3d_comparison.png",
        dpi=160,
        bbox_inches="tight",
    )
    plt.close(fig_phi)
    plt.close(fig_temp)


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
    outputs = [
        figure_dir / "mass_curves_30d.png",
        figure_dir / "paired_mass_response_30d.png",
        figure_dir / "thermal_forcing_at_draft_30d.png",
        figure_dir / "melt_components_response_30d.png",
        figure_dir / "energy_residual_30d.png",
        figure_dir / "NZ_A_2024_phi_3d_comparison.png",
        figure_dir / "NZ_A_2024_temperature_3d_comparison.png",
        evidence_dir / "stage13_primary_30d_summary.csv",
        evidence_dir / "stage13_primary_30d_qa.json",
        evidence_dir / "stage13_primary_30d_provenance.json",
    ]
    existing = [path for path in outputs if path.exists()]
    if existing and not args.overwrite:
        raise SystemExit(
            "refusing to overwrite existing analysis artifacts; pass --overwrite "
            "only to regenerate these outputs"
        )

    manifest, loaded = load_matrix(manifest_path)
    rows = make_summary_rows(manifest, loaded)
    figure_dir.mkdir(parents=True, exist_ok=True)
    evidence_dir.mkdir(parents=True, exist_ok=True)
    write_summary(evidence_dir / "stage13_primary_30d_summary.csv", rows)
    (evidence_dir / "stage13_primary_30d_qa.json").write_text(
        json.dumps(loaded["qa"], indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    provenance_path = write_curated_provenance(
        evidence_dir, manifest_path, manifest
    )

    invalid_note = "Invalid cooling omitted: FJL_A 2020 −0.10 °C; FJL_A 2024 −0.05 and −0.10 °C."
    plot_mass_curves(manifest, loaded, figure_dir, invalid_note)
    plot_paired_mass_response(manifest, loaded, figure_dir, invalid_note)
    plot_thermal_forcing(manifest, loaded, figure_dir, invalid_note)
    plot_component_response(manifest, loaded, figure_dir, invalid_note)
    plot_energy_residual(manifest, loaded, figure_dir, invalid_note)
    plot_voxel_comparison(manifest, loaded, figure_dir)
    print(f"manifest status: {manifest['status']}")
    print(f"run statuses: {loaded['qa']['status_counts']}")
    print(f"summary: {evidence_dir / 'stage13_primary_30d_summary.csv'}")
    print(f"provenance: {provenance_path}")
    print(f"figures: {figure_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
