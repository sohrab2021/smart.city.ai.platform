# Git LFS and large-asset policy

این راهنما سیاست نگهداری فایل‌های حجیم در مخزن **Smart City AI Platform** را مشخص می‌کند.  
This document defines the large-asset storage policy for the repository.

## 1. What belongs in Git LFS?

Use Git LFS for versioned, binary assets that are genuinely needed by developers or reproducible pipelines:

- AI weights/checkpoints: `.pt`, `.pth`, `.onnx`, `.safetensors`, `.h5`, `.hdf5`, `.ckpt`, `.bin`.
- GIS rasters/containers and point clouds: `.tif`, `.tiff`, `.gpkg`, `.nc`, `.las`, `.laz`.
- Shapefile components: `.shp`, `.shx`, `.dbf`, `.prj`, `.cpg`. Keep the related sidecar files together.
- Large analytics/capture files: `.parquet`, `.pcap`, `.pcapng`, `.csv.gz`.

`GeoJSON`, ordinary `.csv`, SQL migrations, source code and configuration remain normal Git files: they are text, reviewable and benefit from line-based diffs.

## 2. What must not be committed?

- Live PostgreSQL/PostGIS data directories, SQLite databases, WAL/SHM files and production backups.
- Credentials, private telemetry exports, personal data or datasets without redistribution permission.
- Generated reports, caches, temporary tiles and model-training scratch outputs.

Keep operational databases and private datasets outside Git. The repository's `.gitignore` excludes common local database files and private artifact directories. A file being ignored is not a substitute for access controls or data-owner approval.

## 3. Configure Git LFS

Install Git LFS on the workstation, then run from the repository root:

```bash
git lfs install
bash scripts/setup-git-lfs.sh
git diff -- .gitattributes
git add .gitattributes
git commit -m "chore: configure Git LFS for large AI and geospatial assets"
git push origin <your-branch>
```

The script is idempotent. Configuration mode only updates tracking rules; it does not migrate existing history, upload LFS objects, or rewrite remote refs.

Verify a path's policy with:

```bash
git check-attr filter -- path/to/model.onnx
git lfs ls-files
```

Expected filter for a tracked pattern: `filter: lfs`.

## 4. Existing history migration (optional, disruptive)

Do **not** rewrite history just because LFS has been enabled. First inspect whether large binaries are actually present in Git history and decide whether migration is worth the disruption.

If migration is necessary:

1. Coordinate a maintenance window; every collaborator must stop pushing and later re-clone or carefully reset their local branches.
2. Create a dedicated migration branch from the intended base. Do not migrate `main` directly.
3. Run configuration mode, review and commit `.gitattributes`.
4. Ensure the worktree is clean, then run:

```bash
bash scripts/setup-git-lfs.sh --migrate-history
```

The script creates a full Git bundle backup and asks for the literal confirmation `MIGRATE`. It migrates matching paths on the current branch only. Tags and other branches are not silently rewritten.

After reviewing the rewritten commits and ensuring the LFS objects are available, push deliberately:

```bash
git push --force-with-lease origin <migration-branch>
git lfs push origin <migration-branch>
```

Never use an unconditional `git push --force`. Do not expire reflogs or run aggressive garbage collection until the rewritten remote refs, LFS objects and backup bundle have all been verified. Git GC is a local maintenance operation; it does not reduce the size of the GitHub-hosted repository by itself.

## 5. GitHub Actions and clone behavior

The repository uses **GitHub Actions**, not GitLab CI. The workflow explicitly uses a depth-1 checkout and disables automatic LFS downloads. This is appropriate while CI jobs test source code, migrations and frontend assets without requiring model weights.

When a future job genuinely needs an LFS object, fetch only the required path after checkout:

```bash
git lfs pull --include="models/approved-model.onnx"
```

Keep `GIT_LFS_SKIP_SMUDGE=1` for jobs that do not need LFS content. GitHub Actions' shallow checkout already avoids full history; do not add a separate GitLab `GIT_DEPTH` setting. Partial clone (`--filter=blob:none`) can be useful for manual developer workflows, but is not necessary for this small repository's CI.

## 6. Quotas, provenance and release discipline

Git LFS stores file contents separately from ordinary Git objects; it does not make storage or bandwidth unlimited. Check the current GitHub plan's LFS storage/bandwidth limits before adding large models or raster collections.

For every shared model or dataset, record source, license/permission, version, checksum, coordinate reference system (for GIS), time range, units and validation status. Do not place operationally sensitive water infrastructure data in a public repository.

## 7. Troubleshooting

- `git: 'lfs' is not a git command`: install Git LFS, then run `git lfs install`.
- A clone contains pointer text instead of content: install Git LFS and run `git lfs pull --include="path/to/required-file"`.
- A file was committed before tracking was configured: adding a pattern does not retroactively convert old commits. Evaluate the optional history migration above.
- A push is rejected for LFS quota or object errors: stop; do not force-push around the failure. Resolve storage/bandwidth or upload the required LFS objects first.
