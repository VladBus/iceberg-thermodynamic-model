#!/usr/bin/env python3
"""Stage 13 track-end figure set in the Stage 12.20 visual style.

The batch has three voxel snapshots per run (start, midpoint, endpoint), so the
3-D animations are intentionally three-frame evolution comparisons rather than
the multi-frame 10-day animations of Stage 12.20. Static per-case time series,
profiles, final-state 3-D panels, and comparative heatmaps are generated from
the manifest-listed runs only.
"""
from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import cm, colors
import numpy as np
from netCDF4 import Dataset
from PIL import Image

from stage13_primary_matrix import (
    OFFSET_COLORS,
    OFFSET_LABELS,
    OFFSETS,
    block_average,
    boundary_surface,
    read_voxel_snapshot,
)
from stage13_track_end_lifetime import load_extension, threshold_crossing_days

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MANIFEST = Path("data/validation/stage13/primary_track_end_v4/run_manifest.json")
DEFAULT_FIGURE_DIR = Path("docs/wiki/stages/stage13/figures/track_end")
COMPARISON_OFFSETS = {
    "FJL_A_2020": (0.0, 0.05, 0.10),
    "NZ_A_2020": (-0.10, 0.0, 0.10),
    "NZ_B_2020": (0.0, 0.05, 0.10),
    "FJL_A_2024": (0.0, 0.05, 0.10),
    "NZ_A_2024": (0.0, 0.05, 0.10),
    "NZ_B_2024": (-0.05, 0.0, 0.10),
}
PROFILE_OFFSETS = {
    "FJL_A_2020": (0.0, 0.10),
    "NZ_A_2020": (-0.10, 0.0, 0.10),
    "NZ_B_2020": (0.0, 0.10),
    "FJL_A_2024": (0.0, 0.10),
    "NZ_A_2024": (0.0, 0.10),
    "NZ_B_2024": (-0.05, 0.0, 0.10),
}


def valid_offsets(case: str, data: dict) -> list[float]:
    return [offset for offset in OFFSETS if (case, offset) in data["runs"]]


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


def profile_from_snapshot(entry: dict, index: int) -> tuple[float, np.ndarray, np.ndarray]:
    path = ROOT / entry["files"]["_voxel.nc"]["path"]
    with Dataset(path, mode="r") as dataset:
        day = float(dataset.variables["time"][index]) / 86400.0
        phi = np.asarray(dataset.variables["phi"][index], dtype=np.float64)
        temperature = np.asarray(dataset.variables["T"][index], dtype=np.float64)
        z = np.asarray(dataset.variables["z"][:], dtype=np.float64)
    core = phi > 0.1
    visible = phi > 0.01
    t_profile = np.full(phi.shape[0], np.nan)
    phi_profile = np.full(phi.shape[0], np.nan)
    for level in range(phi.shape[0]):
        if np.any(core[level]):
            t_profile[level] = temperature[level][core[level]].mean()
        if np.any(visible[level]):
            phi_profile[level] = phi[level][visible[level]].mean()
    return day, t_profile, phi_profile, z


def plot_case_time_series(case: str, data: dict, figure_dir: Path) -> Path:
    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    offsets = valid_offsets(case, data)
    control = data["controls"][case]
    mass0 = control["mass"][0]
    for offset in offsets:
        run = data["runs"][(case, offset)]
        color = OFFSET_COLORS[offset]
        label = OFFSET_LABELS[offset]
        mass_days, mass_daily = daily_mean(run["time_days"], run["mass"])
        draft_days, draft_daily = daily_mean(run["time_days"], run["draft"])
        axes[0, 0].plot(
            mass_days, rolling_mean(100.0 * (1.0 - mass_daily / mass0), 3),
            color=color, linewidth=1.5, label=label,
        )
        axes[0, 1].plot(
            draft_days, rolling_mean(draft_daily, 5), color=color, linewidth=1.5,
            label=label,
        )
    component_specs = (
        ("basal", "voxel_mass_loss_basal", "#2166ac", "-"),
        ("lateral", "voxel_mass_loss_lateral", "#d95f02", "--"),
        ("surface", "voxel_mass_loss_surface", "#7570b3", "-."),
        ("flush", "voxel_mass_loss_flush", "#1b9e77", ":"),
    )
    for offset, linestyle in ((0.0, "-"), (0.10, "--")):
        if (case, offset) not in data["runs"]:
            continue
        run = data["runs"][(case, offset)]
        for label, field, color, base_style in component_specs:
            # The voxel loss arrays in run.nc are already cumulative.
            days, daily = daily_mean(run["time_days"], run[field])
            axes[1, 0].plot(
                days, rolling_mean(100.0 * daily / mass0, 3),
                color=color, linestyle=linestyle if offset != 0.0 else base_style,
                linewidth=1.3, label=f"{label} {OFFSET_LABELS[offset]}",
            )
    t_axis = axes[1, 1]
    t_days, t_daily = daily_mean(control["time_days"], control["ocean_T_draft"])
    s_days, s_daily = daily_mean(control["time_days"], 1000.0 * control["ocean_S_draft"])
    t_axis.plot(
        t_days, rolling_mean(t_daily, 3),
        color="#c00000", linewidth=1.5, label="water T (3-day mean)",
    )
    t_axis.set_ylabel("T at draft, °C (3-day mean)", color="#c00000")
    t_axis.tick_params(axis="y", colors="#c00000")
    s_axis = t_axis.twinx()
    s_axis.plot(
        s_days, rolling_mean(s_daily, 3),
        color="#1f4e79", linewidth=1.5, label="water S (3-day mean)",
    )
    s_axis.set_ylabel("S at draft, ‰ (3-day mean)", color="#1f4e79")
    s_axis.tick_params(axis="y", colors="#1f4e79")

    axes[0, 0].set_ylabel("mass loss, % of initial (3-day mean)")
    axes[0, 1].set_ylabel("draft, m (5-day mean)")
    axes[1, 0].set_ylabel("cumulative loss, % of initial (3-day mean)")
    for axis in axes.ravel():
        axis.grid(alpha=0.22)
        axis.set_xlabel("days along prescribed track")
    axes[0, 0].legend(fontsize=7, ncol=2, frameon=False)
    axes[0, 1].legend(fontsize=7, ncol=2, frameon=False)
    axes[1, 0].legend(fontsize=6, ncol=2, frameon=False)
    t_axis.legend(fontsize=7, frameon=False, loc="upper left")
    fig.suptitle(f"{case.replace('_', ' ')}: prescribed-track time series", fontsize=12)
    fig.subplots_adjust(left=0.08, right=0.92, top=0.93, bottom=0.08, hspace=0.28, wspace=0.30)
    out = figure_dir / f"time_series_{case}_track_end.png"
    fig.savefig(out, dpi=170, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_case_profiles(case: str, data: dict, figure_dir: Path) -> Path:
    offsets = [offset for offset in PROFILE_OFFSETS[case] if (case, offset) in data["runs"]]
    fig, axes = plt.subplots(3, 2, figsize=(11.5, 10.5), sharey=True)
    for row, snapshot_index in enumerate((0, 1, 2)):
        for offset in offsets:
            entry = data["entries"][(case, offset)]
            day, t_profile, phi_profile, z = profile_from_snapshot(entry, snapshot_index)
            depth = z[-1] - z
            color = OFFSET_COLORS[offset]
            axes[row, 0].plot(t_profile, depth, color=color, linewidth=1.5,
                              label=f"{OFFSET_LABELS[offset]} ({day:.1f} d)")
            axes[row, 1].plot(phi_profile, depth, color=color, linewidth=1.5,
                              label=f"{OFFSET_LABELS[offset]} ({day:.1f} d)")
        snapshot_label = ("initial state", "midpoint", "endpoint")[row]
        axes[row, 0].set_title(f"saved snapshot {row + 1} — {snapshot_label}", fontsize=9)
        axes[row, 0].set_xlabel("T, °C")
        axes[row, 1].set_xlabel("φ, fraction")
        axes[row, 0].set_ylabel("depth, m")
        axes[row, 0].set_xlim(-30, 2)
        axes[row, 1].set_xlim(0, 1)
        for axis in axes[row]:
            axis.grid(alpha=0.22)
            axis.legend(fontsize=7, frameon=False)
    fig.suptitle(f"{case.replace('_', ' ')}: ice-temperature and ice-fraction profiles", fontsize=12)
    fig.subplots_adjust(left=0.09, right=0.98, top=0.94, bottom=0.06, hspace=0.28, wspace=0.18)
    out = figure_dir / f"profiles_{case}_track_end.png"
    fig.savefig(out, dpi=170, bbox_inches="tight")
    plt.close(fig)
    return out


def set_3d_axes(axis, nx: int, ny: int, nz: int) -> None:
    axis.set_xlim(0, nx)
    axis.set_ylim(0, ny)
    axis.set_zlim(0, nz)
    axis.set_box_aspect((1, 1, 1))
    axis.view_init(elev=22, azim=-60)
    axis.set_xticks(np.linspace(0, nx, 3))
    axis.set_yticks(np.linspace(0, ny, 3))
    axis.set_zticks(np.linspace(0, nz, 3))
    axis.set_xticklabels(("0", "50", "100"), fontsize=7)
    axis.set_yticklabels(("0", "50", "100"), fontsize=7)
    axis.set_zticklabels(("0", "50", "100"), fontsize=7)
    axis.set_xlabel("x, m", fontsize=8)
    axis.set_ylabel("y, m", fontsize=8)
    axis.set_zlabel("z, m", fontsize=8)


def plot_final_state_3d(case: str, data: dict, figure_dir: Path) -> Path:
    offsets = COMPARISON_OFFSETS[case]
    fig = plt.figure(figsize=(15, 8.5))
    for col, offset in enumerate(offsets):
        entry = data["entries"][(case, offset)]
        run = data["runs"][(case, offset)]
        remaining_percent = 100.0 * run["mass"][-1] / run["mass"][0]
        day, phi_raw, temperature_raw, _ = read_voxel_snapshot(
            ROOT / entry["files"]["_voxel.nc"]["path"], -1
        )
        phi = block_average(phi_raw, target=24)
        temperature = block_average(phi_raw * temperature_raw, target=24) / np.maximum(phi, 1.0e-6)
        phi_xyz = phi.transpose(2, 1, 0)
        temperature_xyz = temperature.transpose(2, 1, 0)
        solid = phi_xyz > 0.01
        surface = boundary_surface(solid)
        axis_phi = fig.add_subplot(2, 3, col + 1, projection="3d")
        axis_phi.voxels(solid, facecolors=cm.Blues(0.25 + 0.75 * phi_xyz), edgecolor="none")
        set_3d_axes(axis_phi, *solid.shape)
        axis_phi.set_title(
            f"{OFFSET_LABELS[offset]} · day {day:.1f} · {remaining_percent:.3g}% m₀",
            fontsize=9,
        )
        axis_temp = fig.add_subplot(2, 3, col + 4, projection="3d")
        axis_temp.voxels(
            surface,
            facecolors=cm.YlOrRd(colors.Normalize(-10.0, 0.0)(temperature_xyz)),
            edgecolor="none",
        )
        set_3d_axes(axis_temp, *solid.shape)
    fig.suptitle(f"{case.replace('_', ' ')}: final prescribed-track state", fontsize=12)
    fig.text(0.5, 0.035, "top: ice fraction φ; bottom: ice-surface temperature", ha="center", fontsize=8)
    fig.subplots_adjust(left=0.02, right=0.86, top=0.93, bottom=0.08, wspace=0.02, hspace=0.12)
    phi_cax = fig.add_axes([0.89, 0.56, 0.012, 0.30])
    temp_cax = fig.add_axes([0.89, 0.14, 0.012, 0.30])
    fig.colorbar(cm.ScalarMappable(norm=colors.Normalize(0, 1), cmap=cm.Blues), cax=phi_cax, label="φ, fraction")
    fig.colorbar(cm.ScalarMappable(norm=colors.Normalize(-10, 0), cmap=cm.YlOrRd), cax=temp_cax, label="T, °C")
    out = figure_dir / f"final_state_3d_{case}_track_end.png"
    fig.savefig(out, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return out


def make_case_gif(case: str, data: dict, figure_dir: Path, variable: str) -> Path:
    offsets = COMPARISON_OFFSETS[case]
    frames = []
    with tempfile.TemporaryDirectory(prefix=f"stage13_{case}_{variable}_", dir="/tmp/opencode") as tmp:
        for snapshot_index in (0, 1, 2):
            fig = plt.figure(figsize=(13, 5.2))
            for col, offset in enumerate(offsets):
                entry = data["entries"][(case, offset)]
                day, phi_raw, temperature_raw, mass = read_voxel_snapshot(
                    ROOT / entry["files"]["_voxel.nc"]["path"], snapshot_index
                )
                remaining_percent = 100.0 * mass / data["runs"][(case, offset)]["mass"][0]
                phi = block_average(phi_raw, target=18)
                temperature = block_average(phi_raw * temperature_raw, target=18) / np.maximum(phi, 1.0e-6)
                phi_xyz = phi.transpose(2, 1, 0)
                temperature_xyz = temperature.transpose(2, 1, 0)
                solid = phi_xyz > 0.01
                surface = boundary_surface(solid)
                axis = fig.add_subplot(1, 3, col + 1, projection="3d")
                if variable == "phi":
                    axis.voxels(solid, facecolors=cm.Blues(0.25 + 0.75 * phi_xyz), edgecolor="none")
                else:
                    axis.voxels(
                        surface,
                        facecolors=cm.YlOrRd(colors.Normalize(-10.0, 0.0)(temperature_xyz)),
                        edgecolor="none",
                    )
                set_3d_axes(axis, *solid.shape)
                axis.set_title(
                    f"{OFFSET_LABELS[offset]} · day {day:.1f} · {remaining_percent:.3g}% m₀",
                    fontsize=8,
                )
            fig.suptitle(
                f"{case.replace('_', ' ')}: {variable} evolution (3 snapshots)",
                fontsize=12,
            )
            fig.subplots_adjust(left=0.03, right=0.91, top=0.88, bottom=0.04, wspace=0.02)
            cax = fig.add_axes([0.93, 0.20, 0.012, 0.58])
            if variable == "phi":
                fig.colorbar(cm.ScalarMappable(norm=colors.Normalize(0, 1), cmap=cm.Blues), cax=cax, label="φ, fraction")
            else:
                fig.colorbar(cm.ScalarMappable(norm=colors.Normalize(-10, 0), cmap=cm.YlOrRd), cax=cax, label="T, °C")
            frame_path = Path(tmp) / f"frame_{snapshot_index}.png"
            fig.savefig(frame_path, dpi=120)
            plt.close(fig)
            frames.append(Image.open(frame_path).convert("P", palette=Image.ADAPTIVE))
        out = figure_dir / f"evolution_{case}_{variable}_track_end.gif"
        frames[0].save(
            out,
            save_all=True,
            append_images=frames[1:],
            duration=[2400, 2400, 4800],
            loop=0,
            optimize=True,
        )
    return out


def plot_heatmaps(data: dict, figure_dir: Path) -> tuple[Path, Path, Path]:
    cases = list(data["controls"].keys())
    offsets = list(OFFSETS)
    t50 = np.full((len(cases), len(offsets)), np.nan)
    delta = np.full_like(t50, np.nan)
    loss = np.full_like(t50, np.nan)
    annotations = [["" for _ in offsets] for _ in cases]
    for i, case in enumerate(cases):
        control_t = threshold_crossing_days(
            data["controls"][case]["time_days"], data["controls"][case]["mass"], 0.50
        )
        for j, offset in enumerate(offsets):
            if (case, offset) not in data["runs"]:
                annotations[i][j] = "invalid"
                continue
            run = data["runs"][(case, offset)]
            t = threshold_crossing_days(run["time_days"], run["mass"], 0.50)
            loss[i, j] = 100.0 * (run["mass"][0] - run["mass"][-1]) / run["mass"][0]
            if t is not None:
                t50[i, j] = t
                annotations[i][j] = f"{t:.1f}"
                if control_t is not None:
                    delta[i, j] = t - control_t
            else:
                annotations[i][j] = "—"
    masked_t = np.ma.masked_invalid(t50)
    masked_d = np.ma.masked_invalid(delta)
    masked_loss = np.ma.masked_invalid(loss)
    fig, axis = plt.subplots(figsize=(8.5, 5.2))
    cmap_t = plt.cm.viridis.copy()
    cmap_t.set_bad("#d9d9d9")
    image = axis.imshow(masked_t, cmap=cmap_t, aspect="auto")
    for i in range(len(cases)):
        for j in range(len(offsets)):
            valid = np.isfinite(t50[i, j])
            color = "#333333"
            if valid:
                color = "white" if t50[i, j] < 90 else "black"
            axis.text(j, i, annotations[i][j], ha="center", va="center", fontsize=8,
                      color=color)
    axis.set_xticks(range(len(offsets)), [OFFSET_LABELS[o] for o in offsets])
    axis.set_yticks(range(len(cases)), [c.replace("_", " ") for c in cases])
    axis.set_xlabel("uniform ocean-temperature offset")
    fig.colorbar(image, ax=axis, label="t50 [d]")
    fig.tight_layout()
    heat_t = figure_dir / "t50_heatmap_track_end.png"
    fig.savefig(heat_t, dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(8.5, 5.2))
    limit = np.nanmax(np.abs(delta)) if np.any(np.isfinite(delta)) else 1.0
    cmap_d = plt.cm.coolwarm.copy()
    cmap_d.set_bad("#d9d9d9")
    image = axis.imshow(masked_d, cmap=cmap_d, vmin=-limit, vmax=limit, aspect="auto")
    for i in range(len(cases)):
        for j in range(len(offsets)):
            text = "" if not np.isfinite(delta[i, j]) else f"{delta[i, j]:+.1f}"
            if not text and annotations[i][j] in ("invalid", "—"):
                text = annotations[i][j]
            color = "black"
            if np.isfinite(delta[i, j]) and abs(delta[i, j]) > 0.55 * limit:
                color = "white"
            axis.text(j, i, text, ha="center", va="center", fontsize=8, color=color)
    axis.set_xticks(range(len(offsets)), [OFFSET_LABELS[o] for o in offsets])
    axis.set_yticks(range(len(cases)), [c.replace("_", " ") for c in cases])
    axis.set_xlabel("uniform ocean-temperature offset")
    fig.colorbar(image, ax=axis, label="Δt50 [d]")
    fig.tight_layout()
    heat_d = figure_dir / "delta_t50_heatmap_track_end.png"
    fig.savefig(heat_d, dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(8.5, 5.2))
    cmap_l = plt.cm.magma.copy()
    cmap_l.set_bad("#d9d9d9")
    image = axis.imshow(masked_loss, cmap=cmap_l, aspect="auto")
    for i in range(len(cases)):
        for j in range(len(offsets)):
            text = "" if not np.isfinite(loss[i, j]) else f"{loss[i, j]:.1f}"
            if not text and annotations[i][j] in ("invalid", "—"):
                text = annotations[i][j]
            valid = np.isfinite(loss[i, j])
            color = "#333333"
            if valid:
                color = "white" if loss[i, j] < 70 else "black"
            axis.text(j, i, text, ha="center", va="center", fontsize=8, color=color)
    axis.set_xticks(range(len(offsets)), [OFFSET_LABELS[o] for o in offsets])
    axis.set_yticks(range(len(cases)), [c.replace("_", " ") for c in cases])
    axis.set_xlabel("uniform ocean-temperature offset")
    fig.colorbar(image, ax=axis, label="mass loss at endpoint, %")
    fig.tight_layout()
    heat_l = figure_dir / "mass_loss_heatmap_track_end.png"
    fig.savefig(heat_l, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return heat_t, heat_d, heat_l


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--figure-dir", type=Path, default=DEFAULT_FIGURE_DIR)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--skip-gifs", action="store_true")
    args = parser.parse_args()

    manifest_path = args.manifest if args.manifest.is_absolute() else ROOT / args.manifest
    figure_dir = args.figure_dir if args.figure_dir.is_absolute() else ROOT / args.figure_dir
    manifest, data = load_extension(manifest_path)
    figure_dir.mkdir(parents=True, exist_ok=True)

    outputs: list[Path] = []
    for case in manifest["selected_cases"]:
        outputs.append(plot_case_time_series(case, data, figure_dir))
        outputs.append(plot_case_profiles(case, data, figure_dir))
        outputs.append(plot_final_state_3d(case, data, figure_dir))
    outputs.extend(plot_heatmaps(data, figure_dir))
    if not args.skip_gifs:
        for case in manifest["selected_cases"]:
            for variable in ("phi", "temperature"):
                outputs.append(make_case_gif(case, data, figure_dir, variable))
    print("generated", len(outputs), "figures")
    for path in outputs:
        print(path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
