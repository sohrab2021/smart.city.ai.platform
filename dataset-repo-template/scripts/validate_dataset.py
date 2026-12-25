#!/usr/bin/env python3
"""Validate a dataset manifest's core fields, safe paths and SHA-256 checksums."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path, PurePosixPath

REQUIRED = {
    "schema_version", "dataset_id", "version", "title", "domain", "description",
    "data_type", "classification", "synthetic", "source", "license", "created_at",
    "temporal_coverage", "spatial_coverage", "files", "quality",
}
SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
SHA256 = re.compile(r"^[a-fA-F0-9]{64}$")


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def parse_datetime(value: object, field: str) -> None:
    if not isinstance(value, str):
        fail(f"{field} must be an ISO-8601 datetime string")
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        fail(f"{field} is not a valid ISO-8601 datetime: {value}")


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/validate_dataset.py <path/to/manifest.json>")
        return 2

    manifest_path = Path(sys.argv[1]).resolve()
    if not manifest_path.is_file():
        fail(f"manifest not found: {manifest_path}")

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot read manifest: {exc}")

    if not isinstance(manifest, dict):
        fail("manifest root must be a JSON object")

    missing = REQUIRED - manifest.keys()
    if missing:
        fail(f"missing required fields: {', '.join(sorted(missing))}")

    if manifest["schema_version"] != "1.0":
        fail("unsupported schema_version; expected 1.0")
    if not isinstance(manifest["dataset_id"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,62}", manifest["dataset_id"]):
        fail("dataset_id must be 3-63 lowercase letters, digits or hyphens")
    if not isinstance(manifest["version"], str) or not SEMVER.fullmatch(manifest["version"]):
        fail("version must use MAJOR.MINOR.PATCH semantic versioning")
    if manifest["classification"] not in {"public", "internal", "restricted"}:
        fail("classification must be public, internal or restricted; never store confidential data here")
    if not isinstance(manifest["synthetic"], bool):
        fail("synthetic must be a boolean")
    if not isinstance(manifest["files"], list) or not manifest["files"]:
        fail("files must be a non-empty array")

    parse_datetime(manifest["created_at"], "created_at")
    source = manifest["source"]
    if not isinstance(source, dict) or not all(source.get(k) for k in ("name", "uri", "accessed_at", "method")):
        fail("source must include name, uri, accessed_at and method")
    parse_datetime(source["accessed_at"], "source.accessed_at")

    license_info = manifest["license"]
    if not isinstance(license_info, dict) or not all(k in license_info for k in ("spdx_id", "attribution", "redistribution_allowed")):
        fail("license must include spdx_id, attribution and redistribution_allowed")

    root = manifest_path.parent.resolve()
    seen = set()
    for entry in manifest["files"]:
        if not isinstance(entry, dict):
            fail("each files[] entry must be an object")
        for key in ("path", "size_bytes", "sha256", "media_type"):
            if key not in entry:
                fail(f"file entry missing {key}")
        rel = PurePosixPath(entry["path"])
        if rel.is_absolute() or ".." in rel.parts or not rel.parts:
            fail(f"unsafe relative file path: {entry['path']}")
        if entry["path"] in seen:
            fail(f"duplicate file path: {entry['path']}")
        seen.add(entry["path"])
        target = (root / Path(*rel.parts)).resolve()
        if root not in target.parents:
            fail(f"path escapes dataset version directory: {entry['path']}")
        if not target.is_file():
            fail(f"file does not exist: {target}")
        if not isinstance(entry["size_bytes"], int) or entry["size_bytes"] < 0:
            fail(f"invalid size_bytes for {entry['path']}")
        if not isinstance(entry["sha256"], str) or not SHA256.fullmatch(entry["sha256"]):
            fail(f"invalid SHA-256 for {entry['path']}")

        digest = hashlib.sha256()
        size = 0
        with target.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
                size += len(chunk)
        if size != entry["size_bytes"]:
            fail(f"size mismatch for {entry['path']}: manifest={entry['size_bytes']} actual={size}")
        if digest.hexdigest().lower() != entry["sha256"].lower():
            fail(f"SHA-256 mismatch for {entry['path']}")

    print(f"OK: {manifest['dataset_id']}@{manifest['version']} — {len(seen)} file(s) verified")
    print("Note: checksum validation does not establish data quality, legal permission or security.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
