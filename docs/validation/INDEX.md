# Stage 12 Validation Workspace and Acquisition Provenance

Stage 12 is **current and not formally closed**. Reports and curated evidence
live in [`docs/wiki/stages/stage12/`](../wiki/stages/stage12/); current physics
and limitations are in [`docs/model/model_physics_status.md`](../model/model_physics_status.md)
and [`KNOWN_ISSUES.md`](../../KNOWN_ISSUES.md).

## Current work

- **12.9b thesis/publication work is active.**
- **No validation computation is currently running.**
- Planned follow-up: ocean warming/cooling sensitivity experiments compared with
  the 2020/2024 references. These experiments have **not** been run; no result is
  claimed here.
- Stage 12 documentation is consolidated through 12.22d; 12.22 is validation
  only, without calibration, using the existing 190-case 8³/12.5 m hindcast.

## Canonical acquisition provenance

| Manifest | Git state | Meaning |
| --- | --- | --- |
| `stage12.9_glorys_manifest.json` | tracked | Versioned acquisition provenance for the completed GLORYS12 subset. |
| `stage12.9_wam_manifest.json` | tracked | Versioned acquisition provenance for the completed WAM subset. |
| `stage12.9_era5_manifest.json` | tracked | Versioned acquisition provenance for the completed ERA5 subset. |
| `stage12.11_data_audit.json` | tracked | Stage 12.11 local data audit. |

These manifests are provenance records, not validation reports. 12.9a acquired
24/24 months for ERA5, GLORYS12 and WAM; no further downloads are needed.

## Completed reports

Use the stage indexes instead of duplicating results here:

- Stage 12 report index: [`../wiki/stages/stage12/README.md`](../wiki/stages/stage12/README.md)
- Historical archive: [`../wiki/INDEX.md`](../wiki/INDEX.md)
- Decisions: [`../DECISIONS.md`](../DECISIONS.md)
- Open issues: [`../../KNOWN_ISSUES.md`](../../KNOWN_ISSUES.md)
