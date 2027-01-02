#!/usr/bin/env bash
set -euo pipefail

main() {
  if [[ ${1:-} == --help || ${1:-} == -h ]]; then
    printf '%s\n' 'Usage: bootstrap.sh' 'Review mise.toml, mise.lock, Taskfile.yml and scripts/ before running setup.'
    return
  fi
  if (($# != 0)); then
    printf '%s\n' 'Usage: bootstrap.sh' >&2
    return 2
  fi
  if [[ $(uname -s) != Linux || $(uname -m) != x86_64 ]]; then
    printf '%s\n' 'bootstrap.sh requires Linux x64. On Windows x64, use bootstrap.ps1.' >&2
    return 1
  fi

  local root version checksum bin shared scratch
  root=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
  cd -- "$root"
  export MISE_CEILING_PATHS
  MISE_CEILING_PATHS=$(dirname -- "$root")
  export MISE_AUTO_INSTALL=false MISE_EXEC_AUTO_INSTALL=false
  version=$(sed -n 's/^mise_version = "\([0-9.]\+\)"$/\1/p' mise.toml)
  checksum=$(sed -n 's/^mise_sha256_linux_x64 = "\([0-9a-f]\{64\}\)"$/\1/p' mise.toml)
  if [[ -z $version || -z $checksum ]]; then
    printf '%s\n' 'Set an exact mise version and Linux checksum in mise.toml.' >&2
    return 1
  fi

  bin="$root/.tools/bin"
  mkdir -p -- "$bin"
  # Checkouts that pin the same mise share one copy, beside the tools that mise installs.
  shared="${MISE_DATA_DIR:-${XDG_DATA_HOME:-$HOME/.local/share}/mise}/bootstrap/$version"
  if [[ ! -f $shared/mise ]] || ! printf '%s  %s\n' "$checksum" "$shared/mise" | sha256sum --check --status; then
    mkdir -p -- "$shared"
    scratch=$(mktemp -d "$shared/download.XXXXXXXX")
    # Keep the cleanup path in the subshell so it is still defined when the trap runs.
    (
      trap 'rm -rf -- "$scratch"' EXIT
      trap 'exit 130' INT
      trap 'exit 143' TERM
      curl --fail --silent --show-error --location --retry 2 --max-time 180 \
        "https://github.com/jdx/mise/releases/download/v$version/mise-v$version-linux-x64" \
        --output "$scratch/mise"
      if ! printf '%s  %s\n' "$checksum" "$scratch/mise" | sha256sum --check --status; then
        printf '%s\n' 'mise download failed SHA-256 verification.' >&2
        exit 1
      fi
      chmod +x "$scratch/mise"
      mv -f -- "$scratch/mise" "$shared/mise"
    )
  fi
  if ! cmp --silent -- "$shared/mise" "$bin/mise"; then
    # Another file system cannot take a hard link.
    ln -f -- "$shared/mise" "$bin/mise" 2>/dev/null ||
      { cp -- "$shared/mise" "$bin/mise.new" && mv -f -- "$bin/mise.new" "$bin/mise"; }
  fi
  "$bin/mise" trust --quiet mise.toml
  "$bin/mise" install --locked task
  "$bin/mise" exec -- task setup
  printf '%s\n' 'From this checkout, run ./.tools/bin/mise exec -- task check.'
}

main "$@"
