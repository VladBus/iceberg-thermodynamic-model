# Stage Report Archive

`docs/wiki/` is the permanent archive of completed stage or substage reports,
curated evidence, and cross-stage historical notes. It is not a working
directory. Start at
`INDEX.md`, then open the relevant `stages/stageXX/README.md`.

## Lifecycle

1. Unfinished validation work stays in `docs/validation/`.
2. Archive completed stage or substage reports and curated evidence in
   `docs/wiki/stages/<stage>/`; an archived arm does not close a broader stage
   that still has active follow-up.
3. Superseded plans, local operational notes, and obsolete non-stage material
   belong in `docs/archive/` if they retain historical value.
4. Model physics, equations, and current formulation status belong in
   `docs/model/`; citations and data assumptions belong in `docs/references/`.

Do not rewrite archived scientific conclusions. Correct a stale conclusion in
current documentation and link to the later decision or report.

## Stage folders

- `stages/stage03/` through `stages/stage10/` contain completed historical work.
- `stages/stage11/` contains all Stage 11 reports and evidence. Stage 11 is
  frozen as a research artifact; it is not a production-validated ocean. Its
  authoritative freeze record is in that folder.
- `stages/stage12/` contains the Stage 12 report/evidence set through 12.22d
  and its closeout with documented limitations (2026-12-10). Stage 12
  acquisition manifests remain in `docs/validation/` as canonical provenance.
- `stages/stage13/` contains the completed primary 30-day and track-end
  lifetime prescribed-track reports. The overall Stage 13 study remains active
  for optional free-drift and reduced-cooling follow-ups; see
  `docs/validation/INDEX.md`.

## Cross-stage topics

`topics/` contains stable reference notes for Fortran dependencies and the
Python environment. These are not substitutes for the current data contract in
`docs/references/` or the current work index in `docs/validation/`. The old ERA5
download note was moved to `docs/archive/ERA5_download.md`.

## Related indexes

- All archived stages: `INDEX.md`.
- Current Stage 13 workspace and Stage 12 acquisition provenance: `../validation/INDEX.md`.
- Current model description: `../model/README.md`.
- Current assumptions and data sources: `../references/README.md`.
- Superseded plans and provenance: `../archive/README.md`.
- Full documentation map: `../README.md`.
