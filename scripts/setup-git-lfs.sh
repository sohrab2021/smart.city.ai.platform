#!/usr/bin/env bash
set -Eeuo pipefail

# Configure Git LFS safely. History rewriting is opt-in and limited to the
# currently checked-out branch; pushing rewritten history is always manual.

readonly INCLUDE_PATTERNS='*.pt,*.pth,*.onnx,*.safetensors,*.h5,*.hdf5,*.ckpt,*.bin,*.tif,*.tiff,*.gpkg,*.nc,*.las,*.laz,*.shp,*.shx,*.dbf,*.prj,*.cpg,*.parquet,*.pcap,*.pcapng,*.csv.gz'

usage() {
  cat <<'USAGE'
Usage:
  bash scripts/setup-git-lfs.sh
  bash scripts/setup-git-lfs.sh --migrate-history

Default mode installs Git LFS locally and tracks the repository's large-asset
patterns in .gitattributes. It does not rewrite history or push anything.

--migrate-history
  Requires a clean worktree and a committed .gitattributes. Creates a full
  git bundle backup, then migrates matching files on the current branch only.
  It rewrites commit IDs. Review the result and coordinate before force-pushing.
USAGE
}

die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }

[[ "${1:-}" == "-h" || "${1:-}" == "--help" ]] && { usage; exit 0; }
[[ $# -le 1 ]] || { usage >&2; exit 2; }
mode="${1:-configure}"
[[ "$mode" == "configure" || "$mode" == "--migrate-history" ]] || { usage >&2; exit 2; }

command -v git >/dev/null 2>&1 || die "Git is required."
git rev-parse --show-toplevel >/dev/null 2>&1 || die "Run this script inside a Git repository."
command -v git-lfs >/dev/null 2>&1 || die "Git LFS is not installed. Install it from https://git-lfs.com/ and retry."

repo_root="$(git rev-parse --show-toplevel)"
cd "$repo_root"
git lfs version

if [[ "$mode" == "configure" ]]; then
  git lfs install --local
  patterns=(
    "*.pt" "*.pth" "*.onnx" "*.safetensors" "*.h5" "*.hdf5" "*.ckpt" "*.bin"
    "*.tif" "*.tiff" "*.gpkg" "*.nc" "*.las" "*.laz"
    "*.shp" "*.shx" "*.dbf" "*.prj" "*.cpg"
    "*.parquet" "*.pcap" "*.pcapng" "*.csv.gz"
  )
  for pattern in "${patterns[@]}"; do
    git lfs track "$pattern"
  done
  printf '\nGit LFS tracking is configured. Review and commit .gitattributes:\n'
  git status --short
  printf '\nNo files were migrated and no remote was modified.\n'
  exit 0
fi

# History migration is deliberately a separate, explicit second operation.
[[ -f .gitattributes ]] || die ".gitattributes is missing; run configure mode and commit it first."
git diff --quiet && git diff --cached --quiet || die "Worktree/index must be clean before history migration. Commit or stash all changes."
branch="$(git symbolic-ref --quiet --short HEAD)" || die "Detached HEAD is not supported."
[[ "$branch" != "main" ]] || die "Refusing to rewrite main directly. Create a dedicated migration branch first."
git lfs install --local

backup_dir="${GIT_LFS_BACKUP_DIR:-..}"
backup_file="$backup_dir/$(basename "$repo_root")-pre-lfs-$(date -u +%Y%m%dT%H%M%SZ).bundle"
mkdir -p "$backup_dir"
[[ ! -e "$backup_file" ]] || die "Backup already exists: $backup_file"
git bundle create "$backup_file" --all
printf 'Full Git bundle backup created: %s\n' "$backup_file"

git lfs migrate info --include="$INCLUDE_PATTERNS" --include-ref="refs/heads/$branch"
printf '\nAbout to rewrite history for branch %s only.\n' "$branch"
read -r -p "Type MIGRATE to continue: " confirmation
[[ "$confirmation" == "MIGRATE" ]] || die "Cancelled; backup retained and history unchanged."

git lfs migrate import --include="$INCLUDE_PATTERNS" --include-ref="refs/heads/$branch"
printf '\nMigration completed for %s. Verify before pushing.\n' "$branch"
printf 'Suggested review: git status --short; git lfs ls-files; git log --oneline -5\n'
printf 'After coordinating with collaborators, push explicitly with:\n'
printf '  git push --force-with-lease origin %q\n' "$branch"
printf '  git lfs push origin %q\n' "$branch"
printf 'This script never force-pushes, deletes refs, expires reflogs or runs git gc.\n'
