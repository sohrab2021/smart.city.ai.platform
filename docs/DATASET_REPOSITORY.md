# Dataset repository architecture / معماری مخزن داده

## هدف

Keep application code and data products independently versioned:

- **Application:** [smart.city.ai.platform](https://github.com/sohrab2021/smart.city.ai.platform) — API, UI, database migrations, model code and deployment.
- **Dataset repository:** proposed **private** repository `sohrab2021/smart-city-datasets` — approved, versioned dataset releases, manifests, provenance and checksums.

The dataset repository has not been created by this change. The connected GitHub integration available to this workflow can inspect and modify existing repositories, but does not expose a create-repository operation. This document and `dataset-repo-template/` are a ready-to-publish bootstrap package; create the target repository as **Private** in GitHub, then push the template as its initial commit.

## Safety and data classification

Treat water infrastructure, dam/reservoir telemetry, station coordinates, facility layouts, SCADA exports, operator records and unredacted time series as restricted by default. Do not upload them until the data owner has approved the exact dataset, fields, spatial resolution, license, audience and retention period. Private repository visibility is not a substitute for authorization, encryption, or least-privilege access.

Allowed classes in manifests:

- `public`: openly licensed and approved for redistribution.
- `internal`: approved for the project team, not public release.
- `restricted`: sensitive operational or personal data; store only after explicit owner/security approval and with narrowly scoped access.
- `confidential`: secrets, credentials and highly sensitive records — **never store in Git or Git LFS**. Use a managed secret/data platform instead.

Never commit production database directories, SQLite/WAL files, backups, credentials, API tokens, MQTT password files, private keys or raw SCADA/actuator data. This platform is advisory-only and must remain isolated from control systems.

## Repository layout

The bootstrap template uses:

```text
smart-city-datasets/
├── .gitattributes
├── .gitignore
├── README.md
├── schemas/
│   └── dataset-manifest.schema.json
├── examples/
│   └── manifest.synthetic.example.json
├── scripts/
│   └── validate_dataset.py
└── datasets/
    └── <domain>/<dataset-id>/<version>/
        ├── manifest.json
        └── files/                 # approved data files tracked by LFS
```

Domains can include `hydrology`, `meteorology`, `satellite`, `gis`, and `iot-public-samples`. Do not put sensitive domain names or asset identifiers into public metadata.

## Versioning and provenance

- Dataset release version uses semantic versioning: `MAJOR.MINOR.PATCH`.
- A release is immutable after publication. Corrections create a new version.
- Every manifest records source owner, acquisition time, original license/permission, attribution, time range, CRS, units, quality notes and file SHA-256.
- Preserve source timestamps and timezone. Normalize analysis timestamps to UTC only with documented conversion.
- Distinguish measured, satellite-derived, reanalysis, simulated and manually entered values. Never blend them without a provenance field.
- For GIS, record CRS (prefer EPSG identifier), geometry type, spatial extent at a safe precision and processing history.
- A checksum proves byte identity, not correctness, provenance, permission or absence of sensitive content.

## LFS and validation

The template tracks approved large binary assets with Git LFS. Keep JSON/YAML/CSV/GeoJSON, SQL and documentation as ordinary text unless a specific file is exceptionally large. Shapefile sidecars are tracked together. Do not store live databases or backups in LFS.

Before committing a dataset version:

```bash
python scripts/validate_dataset.py datasets/<domain>/<dataset-id>/<version>/manifest.json
git lfs ls-files
git status --short
```

The validator checks required metadata, safe relative paths, file presence and SHA-256. It does not certify data quality, legal rights, privacy or security; those require human review.

## Connecting application releases

The application repository should reference a dataset by immutable repository URL + dataset ID + version + manifest SHA-256. Do not copy raw data into the application repository. A future ingestion pipeline should fetch only explicitly approved versions using a read-only, least-privilege credential stored in CI secrets. CI for ordinary code changes should not download full datasets.

## Initial candidate datasets

No real dataset is included in this bootstrap. Candidate acquisition paths are documented in [Iran hydrology data sources](IRAN_HYDROLOGY_DATA_SOURCES.md). In particular, the Latyan watershed research dataset described there is not dam inflow; verify its columns, semantics, license and watershed relationship before accepting it. Public satellite/reanalysis products must remain labelled as estimates, not ground measurements.

## Create and initialize the private repository

1. In GitHub, create `sohrab2021/smart-city-datasets` with **Private** visibility and no auto-generated README/license (the template contains these).
2. Copy the contents of `dataset-repo-template/` to the new repository root.
3. Push the initial commit, then enable branch protection and require review for changes to manifests and release metadata.
4. Grant access only to named maintainers; use read-only deploy credentials for consumers.
5. Confirm Git LFS quota and bandwidth before adding large raster/model files.
6. Review data-owner approval and classification before every upload.

The current GitHub connector cannot create a new repository, so the repository creation and initial push are the only manual bootstrap steps. No data has been uploaded by this change.
