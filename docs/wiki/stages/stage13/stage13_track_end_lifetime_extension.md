# Stage 13 — Track-End Lifetime Extension on Prescribed Stage 12.20 Trajectories

**Date:** 2026-12-12

**Status:** COMPLETED — track-end arm. The overall Stage 13 study remains
ACTIVE for optional free-drift and reduced-cooling follow-ups.

**Classification:** B — model sensitivity under prescribed reanalysis forcing;
not observational validation.

## DONE

- Extended the six Stage 12.20 2020/2024 cases from 30 days to each case's exact
  archived hourly endpoint, without holding the last position or extrapolating
  the track.
- Completed all six zero-offset controls. All passed the long-horizon control
  gate, including the D-87 terminal grounding-step check where applicable.
- Recorded 30 case/offset entries: 6 controls, 15 valid perturbations
  (13 `COMPLETE` plus 2 curated near-zero melt-outs), and 9
  `INVALID_COOLING_TF` cells that stopped at the model-consistent `Tf(S,p)`
  guard. The 21 valid output rows therefore include the six controls.
- Produced the lifetime summary, QA/provenance records, mass curves, threshold
  figure, and matched 3-D NZ_A 2020 control/cooling/warming panels.

## CHANGED

- Added resume support to
  `python/validation/stage13_run_primary_matrix.py`; the v4 batch was resumed
  after an external session/WSL interruption without rerunning completed
  controls.
- Added the manifest-driven lifetime analysis
  `python/analysis/stage13_track_end_lifetime.py` and focused tests in
  `python/tests/test_stage13_track_end_lifetime.py`.
- Added the figure-set generator
  `python/analysis/stage13_track_end_figures.py` (time series, profiles, final
  3-D states, GIFs, heatmaps) and the evidence under `evidence/track_end/`.
  No model equation, constant, or production default was changed. MCOI
  submission materials were not modified.

## Design

Each case replayed its Stage 12.20 saved position and ice-velocity track under
`--strict-ocean --stop-on-grounding --prescribed_trajectory --track-atmosphere`,
with `VOXEL_ENABLED=true`, 100³/1 m, `dt=3600 s`, and waves/Stokes drift off.
Only the ocean temperature was shifted by `ΔT = 0, ±0.05, ±0.10 °C`; salinity,
currents, ERA5, sea ice, and the trajectory were held fixed.

The prescribed arm ends at the exact final hourly timestamp of the reference
track. This preserves the full archived segment but does not create a natural
free-drift lifetime after a strict-ocean or grounding stop. Thresholds are
computed from the hourly mass series by linear interpolation; runs that do not
reach a threshold before their stop are marked as censored at the actual end.

### Control gate

The exact 30-day gate is unchanged. The long-track controls use D-86:
scale-aware mass/draft limits (`max(0.05 kg, 2×float32 spacing)` and
`max(1×10⁻⁶ m, 2×float32 spacing)`), `|ΔT_draft| ≤ 5×10⁻⁵ °C`,
`|ΔS_draft| ≤ 1×10⁻⁸`, cumulative component losses within
`max(0.05 kg, 1×10⁻⁶ × cumulative total)`, exact event time/cell geometry, and
`t50/t90/t99` within one hour. D-87 applies D-86 through record `N-2` when the
reference endpoint is `grounded=1`, and checks the terminal grounding step
separately with a `1×10⁻³` relative limit.

All six controls pass. The largest interior mass differences were 0.03125 kg
(FJL_A 2020) and 64 kg (NZ_A 2020, two float32 spacings at 418 thousand t); the
other four controls were exact in mass. NZ_B 2020 and NZ_A 2024 used the terminal
grounding exception; their terminal mass differences were 0.041% and 0.052%.
The control `t50` values are identical to the Stage 12.20 mass series under the
same hourly interpolation:

| Case | Endpoint [d] | Control t50 [d] | Control t90 [d] | Control t99 [d] |
| --- | ---: | ---: | ---: | ---: |
| FJL_A 2020 | 323.792 | 135.233 | 224.008 | 285.772 |
| NZ_A 2020 | 63.083 | 45.138 | — | — |
| NZ_B 2020 | 160.958 | 120.778 | — | — |
| FJL_A 2024 | 117.542 | 60.833 | — | — |
| NZ_A 2024 | 197.083 | 32.063 | — | — |
| NZ_B 2024 | 49.792 | — | — | — |

The slightly different values in the Stage 12.20 report table (for example
FJL_A 2020 t50 = 135.5 d) come from its daily sampling/interpolation, not from a
control mismatch.

## Matrix completeness and invalid cooling

The nine invalid cooling cells are:

| Case | `−0.05 °C` | `−0.10 °C` |
| --- | --- | --- |
| FJL_A 2020 | `INVALID_COOLING_TF` | `INVALID_COOLING_TF` |
| NZ_B 2020 | `INVALID_COOLING_TF` | `INVALID_COOLING_TF` |
| FJL_A 2024 | `INVALID_COOLING_TF` | `INVALID_COOLING_TF` |
| NZ_A 2024 | `INVALID_COOLING_TF` | `INVALID_COOLING_TF` |
| NZ_B 2024 | valid | `INVALID_COOLING_TF` |

They stopped before producing a melt response when a wet profile level became
colder than `Tf(S,p)`. The longer horizon reaches colder/fresher layers than the
30-day matrix, so the set of admissible cooling cells is horizon-dependent.
Only NZ_A 2020 accepted both cooling levels; NZ_B 2024 accepted only `−0.05 °C`.

### Curated near-zero melt-outs

FJL_A 2020 `+0.05` and `+0.10 °C` have manifest status `SHORT_RUN` because the
prescribed routine deactivates the body without printing the free-drift
`melted away` message. Their final mass fractions are `9.58×10⁻⁶` and
`1.26×10⁻⁵` of initial mass (8.7 and 11.5 t from about 910 thousand t). The
control also ends at `1.20×10⁻⁵` (10.9 t) at its 323.79 d endpoint, so all three
FJL_A 2020 runs are effectively melted out; only the two warming runs required
curation because the runner marked them `SHORT_RUN`. They are treated as
`MELTED_OUT_CURATED` in the analysis, not as technical failures. No other valid
run required curation.

## Lifetime results

`t50` is the primary lifetime metric; `t90`/`t99` are reported where reached.
A dash means not reached before the actual stop; the censoring time is in the
summary CSV. `Δloss` is the change in mass loss at the same endpoint relative
to the control, in percentage points.

| Case | `ΔT` [°C] | t50 [d] | `Δt50` [d] | t90 [d] | t99 [d] | End [d] | Mass loss [%] | `Δloss` [pp] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FJL_A 2020 | 0.00 | 135.23 | 0.00 | 224.01 | 285.77 | 323.79 | 99.999 | 0.000 |
| FJL_A 2020 | +0.05 | 132.31 | −2.92 | 217.59 | 279.58 | 320.50 | 99.999 | 0.000 |
| FJL_A 2020 | +0.10 | 115.98 | −19.26 | 212.91 | 273.89 | 317.21 | 99.999 | 0.000 |
| NZ_A 2020 | 0.00 | 45.14 | 0.00 | — | — | 63.08 | 55.482 | 0.000 |
| NZ_A 2020 | −0.05 | 46.10 | +0.96 | — | — | 63.08 | 54.766 | −0.715 |
| NZ_A 2020 | +0.05 | 42.12 | −3.02 | — | — | 63.08 | 56.851 | +1.369 |
| NZ_A 2020 | −0.10 | 46.93 | +1.79 | — | — | 63.08 | 54.050 | −1.432 |
| NZ_A 2020 | +0.10 | 40.90 | −4.24 | — | — | 63.08 | 58.055 | +2.574 |
| NZ_B 2020 | 0.00 | 120.78 | 0.00 | — | — | 160.96 | 60.704 | 0.000 |
| NZ_B 2020 | +0.05 | 114.60 | −6.18 | — | — | 160.96 | 62.849 | +2.145 |
| NZ_B 2020 | +0.10 | 110.08 | −10.70 | — | — | 160.96 | 65.226 | +4.521 |
| FJL_A 2024 | 0.00 | 60.83 | 0.00 | — | — | 117.54 | 67.395 | 0.000 |
| FJL_A 2024 | +0.05 | 60.19 | −0.65 | — | — | 117.54 | 68.523 | +1.128 |
| FJL_A 2024 | +0.10 | 58.91 | −1.93 | — | — | 117.54 | 69.513 | +2.118 |
| NZ_A 2024 | 0.00 | 32.06 | 0.00 | — | — | 197.08 | 87.452 | 0.000 |
| NZ_A 2024 | +0.05 | 31.60 | −0.47 | — | — | 197.08 | 88.786 | +1.334 |
| NZ_A 2024 | +0.10 | 30.12 | −1.94 | 195.83 | — | 197.08 | 90.511 | +3.059 |
| NZ_B 2024 | 0.00 | — | — | — | — | 49.79 | 30.800 | 0.000 |
| NZ_B 2024 | −0.05 | — | — | — | — | 49.79 | 29.863 | −0.937 |
| NZ_B 2024 | +0.05 | — | — | — | — | 49.79 | 32.160 | +1.361 |
| NZ_B 2024 | +0.10 | — | — | — | — | 49.79 | 33.620 | +2.821 |

Across valid responses, `t50` was reached in 17 of 21 rows, `t90` in 4, and
`t99` in 3. The warming response is case-dependent but consistently shortens
`t50`: at `+0.05 °C`, the five cases with a control `t50` change by
−6.18 to −0.47 d (median −2.92 d); at `+0.10 °C`, they change by
−19.26 to −1.94 d (median −4.24 d). Valid cooling with a reached `t50` exists only for NZ_A 2020 (`+0.96 d` at
`−0.05 °C`, `+1.79 d` at `−0.10 °C`); NZ_B 2024 `−0.05 °C` is also valid but
does not reach `t50` before its endpoint. These are paired case results, not six
independent regional replicates.

At the same endpoint, warming retained less mass: `+0.05 °C` gives −19.52 to
−0.065 thousand t and `+0.10 °C` gives −41.14 to −0.25 thousand t relative to
control. Cooling retained +6.51 to +13.03 thousand t where valid (1 thousand t =
10³ t = 10⁶ kg; the evidence CSV stores kg). The FJL_A 2020 endpoint
differences are only −65 t (`+0.05 °C`) and −245 t (`+0.10 °C`) because control
and warming are all near zero; its lifetime shortening is expressed by
`t50/t90/t99`, not by an endpoint mass difference.

The largest sensitivity is FJL_A 2020 at `+0.10 °C` (`t50` −19.3 d, `t99`
−11.9 d), followed by NZ_B 2020 `+0.10 °C` (`t50` −10.7 d). NZ_A 2024 `+0.10 °C`
reaches `t90` at 195.83 d, whereas its control ends at 197.08 d with 87.45%
loss and no `t90`; NZ_B 2024 does not reach `t50` in any tested scenario.

## Figures

### Overview and comparisons

- [Remaining-mass curves to each track endpoint](figures/track_end/mass_curves_track_end.png)
- [t50/t90/t99 threshold times](figures/track_end/lifetime_thresholds_track_end.png)
- [t50 heatmap](figures/track_end/t50_heatmap_track_end.png)
- [Δt50 heatmap](figures/track_end/delta_t50_heatmap_track_end.png)
- [Endpoint mass-loss heatmap](figures/track_end/mass_loss_heatmap_track_end.png)
- [NZ_A 2020 matched 3-D ice fraction](figures/track_end/NZ_A_2020_track_end_phi_3d_comparison.png)
- [NZ_A 2020 matched 3-D ice-surface temperature](figures/track_end/NZ_A_2020_track_end_temperature_3d_comparison.png)

### Per-case figure set

Each row contains the time series, temperature/ice-fraction profiles at the
three saved snapshots, final-state 3-D comparison, and the three-frame φ/T
evolution GIF. The comparison triplet is `−0.10/0/+0.10 °C` for NZ_A 2020,
`−0.05/0/+0.10 °C` for NZ_B 2024, and `0/+0.05/+0.10 °C` elsewhere (the
available valid warm/cool levels differ by case).

| Case | Time series | Profiles | Final 3-D | φ GIF | T GIF |
| --- | --- | --- | --- | --- | --- |
| FJL_A 2020 | [PNG](figures/track_end/time_series_FJL_A_2020_track_end.png) | [PNG](figures/track_end/profiles_FJL_A_2020_track_end.png) | [PNG](figures/track_end/final_state_3d_FJL_A_2020_track_end.png) | [GIF](figures/track_end/evolution_FJL_A_2020_phi_track_end.gif) | [GIF](figures/track_end/evolution_FJL_A_2020_temperature_track_end.gif) |
| NZ_A 2020 | [PNG](figures/track_end/time_series_NZ_A_2020_track_end.png) | [PNG](figures/track_end/profiles_NZ_A_2020_track_end.png) | [PNG](figures/track_end/final_state_3d_NZ_A_2020_track_end.png) | [GIF](figures/track_end/evolution_NZ_A_2020_phi_track_end.gif) | [GIF](figures/track_end/evolution_NZ_A_2020_temperature_track_end.gif) |
| NZ_B 2020 | [PNG](figures/track_end/time_series_NZ_B_2020_track_end.png) | [PNG](figures/track_end/profiles_NZ_B_2020_track_end.png) | [PNG](figures/track_end/final_state_3d_NZ_B_2020_track_end.png) | [GIF](figures/track_end/evolution_NZ_B_2020_phi_track_end.gif) | [GIF](figures/track_end/evolution_NZ_B_2020_temperature_track_end.gif) |
| FJL_A 2024 | [PNG](figures/track_end/time_series_FJL_A_2024_track_end.png) | [PNG](figures/track_end/profiles_FJL_A_2024_track_end.png) | [PNG](figures/track_end/final_state_3d_FJL_A_2024_track_end.png) | [GIF](figures/track_end/evolution_FJL_A_2024_phi_track_end.gif) | [GIF](figures/track_end/evolution_FJL_A_2024_temperature_track_end.gif) |
| NZ_A 2024 | [PNG](figures/track_end/time_series_NZ_A_2024_track_end.png) | [PNG](figures/track_end/profiles_NZ_A_2024_track_end.png) | [PNG](figures/track_end/final_state_3d_NZ_A_2024_track_end.png) | [GIF](figures/track_end/evolution_NZ_A_2024_phi_track_end.gif) | [GIF](figures/track_end/evolution_NZ_A_2024_temperature_track_end.gif) |
| NZ_B 2024 | [PNG](figures/track_end/time_series_NZ_B_2024_track_end.png) | [PNG](figures/track_end/profiles_NZ_B_2024_track_end.png) | [PNG](figures/track_end/final_state_3d_NZ_B_2024_track_end.png) | [GIF](figures/track_end/evolution_NZ_B_2024_phi_track_end.gif) | [GIF](figures/track_end/evolution_NZ_B_2024_temperature_track_end.gif) |

The overview mass curves and per-case time-series panels use daily means and
3-day/5-day running means to suppress hourly voxel-geometry quantization; the
raw hourly series remain in the run outputs. Step changes that survive this
display smoothing are prescribed-forcing/trajectory sampling features, not
integration noise. In the threshold figure, dashed horizontal bars mark each
case's actual track end, and triangles are plotted at that stop rather than at
an inferred crossing. The GIFs contain three frames (start, midpoint, endpoint)
because the long runs saved three voxel snapshots, not the 10-day snapshot
series used in Stage 12.20; each frame is annotated with the remaining mass
fraction. The frames hold 2.4/2.4/4.8 s; a denser animation would require
rerunning selected cases with `--voxel-snapshot-days`. The 3-D temperature panels
show the exposed ice surface (mostly pinned near the freezing point); the
interior signal is in the T(z) profiles. The exposed surface can be locally
colder in a warmed run where faster erosion removes the surface layer and
reveals colder interior; that is not evidence of weaker interior warming. The
3-D panels are illustrative geometry/thermal comparisons, not maps of observed
drift. Track maps are omitted because the prescribed trajectories are identical
and their zero differences are recorded in QA.

## Energy and mass diagnostics

Across valid runs, the maximum absolute energy-ledger residual was
0.028–0.820% of the cumulative latent term; the final absolute residual was
≤0.017%. The maximum mass residual was 61.3 kg. These are internal diagnostics,
not independent conservation or observational validation. Exact values are in
[`evidence/track_end/stage13_track_end_summary.csv`](evidence/track_end/stage13_track_end_summary.csv).

## Limitations

- The six source tracks are model-generated, partly truncated Stage 12.20 paths,
  not observed drift; the six cases are not independent regional replicates.
- Track endpoints censor the lifetime: strict-ocean and grounding stops do not
  become natural free-drift lifetimes. `t90/t99` are unavailable for most cases.
- The cooling design is incomplete: 9 cells fail `Tf`, only NZ_A 2020 accepts
  both levels, and reduced common cooling levels were not run.
- The optional free-drift response arm was not run; this report is a
  prescribed-track sensitivity.
- Two near-zero FJL warming runs are manifest `SHORT_RUN` and are curated as
  melt-outs; the distinction must remain visible in downstream use.
- The 100³/1 m model retains the Stage 12 resolution, physics, and calibration
  limitations. This is not a climate projection or an observational validation.

## Tests and provenance

- `python/tests/test_stage13_run_primary_matrix.py` — 12 checks, 0 errors.
- `python/tests/test_stage13_track_end_lifetime.py` — 3 checks, 0 errors.
- `python/tests/test_stage13_primary_matrix.py` — 4 checks, 0 errors.
- The v4 manifest records 30 entries, six passing controls, two resume events,
  and verified artifact sizes; the local run bundle is
  `data/validation/stage13/primary_track_end_v4/` (gitignored).
- Curated evidence: [`summary.csv`](evidence/track_end/stage13_track_end_summary.csv),
  [`QA.json`](evidence/track_end/stage13_track_end_qa.json), and
  [`provenance.json`](evidence/track_end/stage13_track_end_provenance.json).
- `scripts/check_docs_links.py` — 331 local links checked, 0 broken;
  `git diff --check` — clean.

## TODO UPDATED

The Stage 13 README and indexes link this completed track-end arm. Stage 13
remains ACTIVE for the optional free-drift/reduced-cooling follow-up; the
primary 30-day and track-end arms are complete.

## GIT

The report and its evidence/figures were archived in commit `b49be2e`; a
follow-up commit added display smoothing, frame mass annotations, and unit
corrections. Raw NetCDF/CSV/voxel outputs and the run manifest remain under the
gitignored `data/validation/stage13/`.

## NEXT

A future free-drift arm or a reduced common cooling level requires a separately
approved design and the same profile `Tf` guard. The present report stands as a
prescribed-track, endpoint-censored sensitivity result.
