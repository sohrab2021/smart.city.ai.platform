# Smart City Datasets

Private, versioned dataset registry for Smart City AI / Smart Water & Dams.

**Do not change this repository to public without a data-owner and security review.** It may eventually contain sensitive water-infrastructure or location information.

## Contents

- `schemas/`: machine-readable dataset manifest contract.
- `examples/`: synthetic metadata example only; contains no real operational data.
- `scripts/validate_dataset.py`: standard-library validator for manifests, file paths and SHA-256.
- `datasets/`: approved immutable releases, organized by domain / dataset ID / semantic version.

## Add a dataset release

Create `datasets/<domain>/<dataset-id>/<MAJOR.MINOR.PATCH>/manifest.json`, then place approved files under that version's `files/` directory. Copy the example manifest and replace every placeholder. Never leave placeholder checksums in a real release.

Generate a checksum:

```bash
sha256sum datasets/<domain>/<dataset-id>/<version>/files/<filename>
```

Validate:

```bash
python scripts/validate_dataset.py datasets/<domain>/<dataset-id>/<version>/manifest.json
git lfs ls-files
```

Commit manifests and files in the same release commit. Tag the release, for example `hydrology-latyan-research-v1.0.0`. Do not amend or force-update a published release tag; publish a new version instead.

## Data policy

- Public data still requires license/attribution review.
- Internal/restricted data requires explicit owner approval and access review.
- Confidential data, secrets, credentials, production DB backups and SCADA/control exports must not be stored here.
- Synthetic samples must be labelled `synthetic`; never present them as observations.
- Do not publish precise coordinates of critical infrastructure without explicit authorization.
- Git LFS is storage, not access control, encryption or unlimited backup.

See `schemas/dataset-manifest.schema.json` for the metadata contract.
