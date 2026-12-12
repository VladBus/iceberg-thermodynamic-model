# Historical Stage Archive

`docs/wiki/stages/` is the permanent archive for completed stage or substage
reports and curated evidence. Unfinished work remains in `docs/validation/`;
archiving a completed arm does not imply that the broader stage is closed.

## Stages

| Stage | Directory | Contents |
| --- | --- | --- |
| 3 | [`stages/stage03/`](stages/stage03/) | Momentum restoration, coupling, and real-grid work |
| 4 | [`stages/stage04/`](stages/stage04/) | ERA5 integration, EOS precision, and convective-cycle investigations |
| 5 | [`stages/stage05/`](stages/stage05/) | Heat input, snowfall, and multi-month validation |
| 6 | [`stages/stage06/`](stages/stage06/) | Grid recovery, domain, calendar, units, and ERA5 records |
| 7 | [`stages/stage07/`](stages/stage07/) | Snow/ice, real grid, and ocean initialization |
| 8 | [`stages/stage08/`](stages/stage08/) | EN4, ocean stability, and legacy iceberg reconstruction |
| 9 | [`stages/stage09/`](stages/stage09/) | Lagrangian iceberg model reconstruction and verification |
| 10 | [`stages/stage10/`](stages/stage10/) | Iceberg thermodynamics modernization, audits, and observational studies |
| 11 | [`stages/stage11/`](stages/stage11/) | Frozen Stage 11 reports, freeze record, evidence, and figures |
| 12 | [`stages/stage12/`](stages/stage12/) | Stage 12 reports through 12.22d and formal closeout with documented limitations (2026-12-10) |
| 13 | [`stages/stage13/`](stages/stage13/) | Completed primary 30-day and track-end lifetime sensitivity arms; overall Stage 13 remains active |

Every stage folder has a `README.md` with its report index and scope.

## Stage 11 freeze

Stage 11 is a **frozen research artifact**, not a production-validated ocean.
Its N², real-tide, 90-day, and production-scheduler validation gates remain
unresolved. The authoritative record is
`stages/stage11/STAGE11_FREEZE.md`; the consolidated summary is
`stages/stage11/SUMMARY.md`.

## Stage 12 closeout and current Stage 13 work

Stage 12 was **closed with documented limitations on 2026-12-10**. Its
report/evidence set through 12.22d and the scope handoff are archived in
[`stages/stage12/`](stages/stage12/); the closeout record is
[`stage12_closeout.md`](stages/stage12/stage12_closeout.md). **12.9a
daily-forcing acquisition is COMPLETE (2026-11-07)** with 24/24 months for
ERA5, GLORYS12, and WAM; the tracked manifests are provenance, not proof that
the gitignored data files are available in a given checkout. The controlled
temperature-sensitivity study was not run in Stage 12 and is transferred to
the current Stage 13 workspace:
[`docs/validation/INDEX.md`](../validation/INDEX.md). Thesis and publication
work continues across stages. Stage 12.8 fallback-forcing results remain
exploratory lower bounds; Stage 12.22 remains validation only, without
calibration. The Stage 13 primary 30-day and track-end lifetime arms are
archived at
[`stages/stage13/stage13_primary_30d_fixed_track_sensitivity.md`](stages/stage13/stage13_primary_30d_fixed_track_sensitivity.md)
and
[`stages/stage13/stage13_track_end_lifetime_extension.md`](stages/stage13/stage13_track_end_lifetime_extension.md).
The overall Stage 13 study remains active for optional free-drift and
reduced-cooling follow-ups, tracked in
[`docs/validation/INDEX.md`](../validation/INDEX.md).

## Cross-cutting topics

`topics/` contains stable historical notes for Fortran dependencies and the
Python environment. The old ERA5 download note is archived at
`docs/archive/ERA5_download.md`. Stage reports remain in their stage folders
rather than being duplicated here.

## Current documentation

- Current physics and equations: [`docs/model/README.md`](../model/README.md).
- Current validation work: [`docs/validation/INDEX.md`](../validation/INDEX.md).
- Data sources and assumptions: [`docs/references/README.md`](../references/README.md).
- Superseded plans and provenance: [`docs/archive/README.md`](../archive/README.md).
- Full documentation map: [`docs/README.md`](../README.md).
