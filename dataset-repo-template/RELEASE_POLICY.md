# Dataset release policy

1. A release directory is immutable after publication. Corrections, reprocessing or metadata changes require a new semantic version.
2. Use one Git tag per release, for example `hydrology-latyan-research-v1.0.0`. Never move or force-update a published tag.
3. Before release, obtain written data-owner permission, review the license and attribution, classify the data, scan for secrets and personal/sensitive information, and validate checksums.
4. Review the CRS, time zone, units, missing-value codes, quality flags, provenance and known limitations with a domain specialist.
5. Keep restricted data in a private repository with least-privilege collaborators. Do not store confidential data, credentials, production backups or actuator/control exports in Git or LFS.
6. Require at least one independent review for manifest and dataset changes. Protect the default branch and disallow force pushes.
7. Record the manifest SHA-256 and Git commit/tag in any application model run that consumes the dataset.
8. Keep raw source files unchanged where permitted; store cleaned/derived products as separate dataset IDs or versions with documented processing history.
9. LFS objects are not a backup strategy. Maintain encrypted, access-controlled backups and periodically test restore.
10. Dataset approval is a human governance decision; a passing schema/checksum validator is not evidence of scientific validity or permission to redistribute.
