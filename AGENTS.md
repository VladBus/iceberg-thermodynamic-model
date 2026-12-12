# AGENTS.md — AARI Iceberg Thermodynamic & Dynamics Model

This file is the short repository entry point for agents. Detailed process rules
are in `RULES.md`; style conventions are in `STYLE.md`; current limitations are
in `KNOWN_ISSUES.md`; the documentation map is `docs/README.md`.

## Current project state

- **Stage 11 is frozen** as a research artifact. Do not present it as a
  production-validated prognostic ocean; see
  `docs/wiki/stages/stage11/STAGE11_FREEZE.md`.
- **Stage 12 is CLOSED WITH DOCUMENTED LIMITATIONS (2026-12-10).** Its report
  set runs through 12.22d; the formal scope closeout is
  `docs/wiki/stages/stage12/stage12_closeout.md`. Stage 12.22 is validation
  only (no calibration): 190 existing cases, 8³/12.5 m, prescribed
  trajectories, seven independence groups; it is not a full-resolution or
  production validation.
- **Stage 13 is CURRENT — controlled ocean-temperature sensitivity.** The
  primary 30-day prescribed-track matrix is reported as a partial scenario grid:
  six controls passed, 21 perturbations completed, and three cooling scenarios
  were rejected by the profile freezing-point guard. The report and active
  follow-up plan are in `docs/wiki/stages/stage13/` and `docs/validation/INDEX.md`.
  The track-end lifetime arm is complete: six controls passed, 15 valid
  perturbations (including two curated near-zero melt-outs), and 9 cooling
  cells rejected by the profile `Tf` guard. The report is in
  `docs/wiki/stages/stage13/stage13_track_end_lifetime_extension.md`. Stage 13
  remains active for optional free-drift/reduced-cooling follow-ups; there is no
  common complete cooling matrix or free-drift result. Thesis and publication
  work continues across stages and is not a Stage 12 closure gate. See
  `docs/wiki/INDEX.md` and `docs/validation/INDEX.md`.
- Check `docs/model/model_physics_status.md`, `docs/DECISIONS.md`, and
  `KNOWN_ISSUES.md` before making claims about physics, switches, or open issues.

## Agent runtime environment (2026-11-28)

- **Host split:** OpenCode Desktop runs on Windows 11. Use the Desktop's
  built-in WSL server for this repository; it runs OpenCode inside Ubuntu as
  user `vlad`, so shell commands and MCP servers are native Linux processes.
  Do not open this repository through the Windows UNC server for model work:
  that path cannot run the native MCP commands.
- **Paths:** from Ubuntu the project is
  `~/Programing_work/vscode_work/iceberg-thermodynamic-model`; from Windows it
  is
  `\\wsl.localhost\Ubuntu\home\vlad\Programing_work\vscode_work\iceberg-thermodynamic-model`.
- **OpenCode V2:** project config is `opencode.jsonc` (native V2 `permissions`,
  `mcp.servers`, `plugins`). Full read/edit/shell/network autonomy is granted;
  `.env` reads still ask. MCP: `context7` (remote), `github` (local
  `mcp-server-github`), `fetch`, `sequential-thinking`, `filesystem` (native
  Linux); `playwright` is disabled because `browse` drives the real Chrome.
  The V1 backup is `opencode.jsonc.v1.bak`.
- **Toolchain:** fpm 0.13.0-alpha, gfortran 15.2.0, NetCDF in `/usr/include`;
  conda env `iceberg-thermodynamic-model` (Python 3.12.13, xarray 2026.7.0,
  numpy 2.5.1, netCDF4 1.7.4, matplotlib 3.11.1). Node 24.19.0 is available at
  `/home/vlad/.nvm/versions/node/v24.19.0/bin` for MCP servers.
- **Code map:** `app/main.f90` is the coupled ocean/sea-ice + iceberg
  orchestrator; `app/iceberg_run.f90` is the standalone Lagrangian run on
  GLORYS12/ERA5. `src/iceberg*.f90` hold the iceberg state, geometry, forcing,
  bulk thermodynamics, and dynamics; `src/voxel_*.f90` hold the Stage 12
  voxel thermal core (Crank-Nicolson/PCG, enthalpy clamp, erosion/flush);
  `src/thermodynamics.f90` is the sea-ice heat balance. Python is auxiliary:
  `python/analysis/`, `python/plotting/`, `python/validation/`, `python/era5/`,
  `python/reanalysis/`, `python/grid/`, `python/ice/`, `python/tides/`,
  `python/tests/`. Post-processing is run-manifest driven; never glob all run
  outputs.

## Before starting work

1. Read `AGENTS.md`, `docs/README.md`, current `git status`, and the relevant
   stage index before opening a new report.
2. Search `KNOWN_ISSUES.md` and `docs/DECISIONS.md` for the issue or topic; if it
   is already recorded, update or close that entry instead of creating a
   duplicate document.
3. Open the linked stage report, test, or decision to see what was actually
   verified. Do not infer results from file names or old summaries.
4. If a new document is still needed, follow the placement rules below and add
   it to the existing index; do not create a second navigation tree.

## Knowledge reuse decision tree

| Situation | Action |
| --- | --- |
| Information is documented and current | Use the authoritative source; do not create another report. |
| Information is documented but outdated | Verify against code/tests/newer reports; update the authoritative document; preserve history; record a decision if scientific applicability changes. |
| Information exists only in a historical report | Update the current source of truth, link to the historical report, and do not copy it wholesale. |
| Information is genuinely new | Choose the correct document category, create one document only when justified, and update indexes/incoming links. |
| Evidence is insufficient | State exactly what is missing, investigate only that gap, and never invent a result or assume an unverified conclusion. |

## Documentation routing

| Need | Read |
| --- | --- |
| Full map and document roles | [`docs/README.md`](docs/README.md) |
| Development, verification, commit, and documentation rules | [`RULES.md`](RULES.md) |
| Code and Markdown style | [`STYLE.md`](STYLE.md) |
| Current issues and constraints | [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md) |
| Current physics and switches | [`docs/model/model_physics_status.md`](docs/model/model_physics_status.md) |
| Equations and conventions | [`docs/model/model_equation_ledger.md`](docs/model/model_equation_ledger.md) |
| Active work status | [`docs/validation/INDEX.md`](docs/validation/INDEX.md) |
| Stage 11 freeze | [`docs/wiki/stages/stage11/STAGE11_FREEZE.md`](docs/wiki/stages/stage11/STAGE11_FREEZE.md) |
| Stage 12 data contract | [`docs/references/reanalysis_data_plan.md`](docs/references/reanalysis_data_plan.md) |
| Completed stage reports | [`docs/wiki/INDEX.md`](docs/wiki/INDEX.md) and each stage `README.md` |
| Superseded plans/provenance | [`docs/archive/README.md`](docs/archive/README.md) |
| Decisions | [`docs/DECISIONS.md`](docs/DECISIONS.md) |
| Data products and provenance | [`docs/references/data_sources.md`](docs/references/data_sources.md) |

## Documentation placement (mandatory)

Before creating or editing a document, classify it:

1. **Current model physics, mathematics, equations, or switches** → `docs/model/`.
   This directory contains no stage plans and no stage reports.
2. **Literature, scientific premises, data sources, or provenance** →
   `docs/references/`.
3. **Completed stage/commit report and its curated evidence** →
   `docs/wiki/stages/<stage>/`. Update that stage's `README.md` and
   `docs/wiki/INDEX.md` in the same change.
4. **Unfinished current validation work** → `docs/validation/` only. It is a
   temporary workspace; move the report and evidence out when the stage closes.
5. **Superseded plans, local operational notes, or old provenance** →
   `docs/archive/`.

Never create a parallel top-level documentation tree, a second index for the
same fact, or a new report when a current source already covers the topic.
Link to the authoritative report, test, or decision instead of copying its
contents. The detailed rules are in `RULES.md`; the map and read order are in
`docs/README.md`.

## Resource discipline

The user's WSL2 instance is configured with **20 GB RAM (19 GiB visible),
8 GB swap, and 12 logical CPUs** (Ryzen 7 8845HS; verified 2026-12-04 with
`free -h` and `nproc`). Heavy builds, full test
batteries, analyses, and data transfers are run **sequentially** as a practical
resource policy, not because of an 8 GB RAM limit. Do not launch multiple
downloads or broad repository scans together. Prefer targeted commands and
bounded output; stop a run before starting another if memory usage is uncertain.
Do not start additional data downloads unless explicitly requested.

## Build and test commands

Always pass `-I/usr/include` because `netcdf.mod` is installed there. With
fpm 0.13.0-alpha, remove `build/` before a test run to avoid stale libraries.

```bash
fpm build --flag "-I/usr/include"
fpm run --flag "-I/usr/include"
rm -rf build
fpm test --flag "-I/usr/include"
```

Fortran strict diagnostics:

```bash
fpm build --flag "-I/usr/include -Wall -Wextra -fcheck=all -ffpe-trap=invalid,zero,overflow"
```

Python uses the external conda environment `iceberg-thermodynamic-model`; do not
create a virtual environment inside the repository.

## Model conventions

- Hydrodynamics use CGS; thermodynamics use SI with temperature in °C and
  salinity as mass fraction (about 0.033–0.035, not PSU). NetCDF output is SI;
  conversions belong at I/O boundaries. See `docs/model/model_equation_ledger.md`.
- The land mask is `8888.0`; compare reals with an epsilon, never `==`.
- Grid axes: X ↔ `j` ↔ `u`; Y ↔ `i` ↔ `v`; the Y axis is inverted.
- Calendar day `d` is `start_date + d days`: day 00 is the initial state and
  day 01 is after one integration day.
- Post-processing must use a run manifest; never glob all run outputs.

## Non-negotiable scientific constraints

- Do not change canonical ocean/sea-ice physics, EOS precision, the
  `0.9e-7` convective threshold, FCT anti-diffusion (`CDY*0`), or the
  `hht<0.01` guard without the documented scientific review and approval in
  `RULES.md`.
- Do not use `grid_mode=TEST` for production claims.
- Do not enable heat (`kl1=1`) without the required ERA5 humidity, cloud, and
  precipitation fields.
- Iceberg forcing remains one-way and offline/prescribed. Do not add two-way
  coupling or unapproved physics.
- Melt coefficients are compile-time constants and require a rebuild.
- Production grid and sea-ice inputs are NetCDF. Legacy grid/ice files are
  offline regression fixtures; do not restore root-level legacy symlinks.
- Never commit credentials, generated data, or run outputs. Check `.gitignore`
  and `RULES.md` before staging. Do not commit or push unless explicitly asked.
