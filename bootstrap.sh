#!/usr/bin/env sh
set -eu

# Bootstrap owns mise and Task only. Task owns the rest of the installation.
if [ -z "${LLMS_ORIGINAL_PATH:-}" ]; then
    LLMS_ORIGINAL_PATH=$PATH
    export LLMS_ORIGINAL_PATH
fi
if [ -z "${LLMS_CALLER_CWD:-}" ]; then
    LLMS_CALLER_CWD=$(pwd)
    export LLMS_CALLER_CWD
fi
repo_root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
cd "$repo_root"

case "$(uname -s)" in
    Linux) operating_system=linux ;;
    Darwin) operating_system=macos ;;
    *) printf '%s\n' 'Use bootstrap.sh on Linux/macOS or bootstrap.ps1 on Windows.' >&2; exit 1 ;;
esac
case "$(uname -m)" in
    x86_64|amd64) architecture=x64 ;;
    aarch64|arm64) architecture=arm64 ;;
    *) printf 'Unsupported CPU: %s\n' "$(uname -m)" >&2; exit 1 ;;
esac
platform="$operating_system-$architecture"

# Tools go to mise's and uv's own per-user folders, which every repository shares.
export MISE_CONFIG_DIR="$repo_root/.tools/mise/config"
export MISE_SYSTEM_CONFIG_DIR="$repo_root/.tools/mise/system"
MISE_CEILING_PATHS=$(dirname -- "$repo_root")
export MISE_CEILING_PATHS
export MISE_TMP_DIR="$repo_root/.tools/tmp"
bin_dir="$repo_root/.tools/bin"
mkdir -p "$bin_dir" "$MISE_TMP_DIR"

mise_version=$(sed -n 's/^mise_version = "\([0-9.]*\)"$/\1/p' mise.toml)
if [ -z "$mise_version" ]; then
    printf '%s\n' 'mise.toml must pin vars.mise_version to an exact release.' >&2
    exit 1
fi
checksum_key=$(printf 'mise_sha256_%s' "$platform" | tr '-' '_')
mise_checksum=$(sed -n "s/^$checksum_key = \"\([0-9a-f]\{64\}\)\"$/\1/p" mise.toml)
if [ -z "$mise_checksum" ]; then
    printf 'mise.toml must pin vars.%s for this platform.\n' "$checksum_key" >&2
    exit 1
fi
mise_bin="$bin_dir/mise"

download() {
    if command -v curl >/dev/null 2>&1; then
        curl -fsSL --retry 3 "$1" -o "$2"
    elif command -v wget >/dev/null 2>&1; then
        wget -q "$1" -O "$2"
    else
        printf '%s\n' 'Install curl or wget to download mise.' >&2
        exit 1
    fi
}

check_checksum() {
    if command -v sha256sum >/dev/null 2>&1; then
        actual_checksum=$(sha256sum "$1" | cut -d ' ' -f 1)
    elif command -v shasum >/dev/null 2>&1; then
        actual_checksum=$(shasum -a 256 "$1" | cut -d ' ' -f 1)
    else
        printf '%s\n' 'Install sha256sum or shasum to verify mise.' >&2
        exit 1
    fi
    if [ "$actual_checksum" != "$2" ]; then
        printf '%s\n' 'Release checksum verification failed for mise.' >&2
        exit 1
    fi
}

# Checkouts that pin the same mise share one copy.
shared_dir="${MISE_DATA_DIR:-${XDG_DATA_HOME:-$HOME/.local/share}/mise}/bootstrap/$mise_version"
shared_mise="$shared_dir/mise"
if [ ! -f "$shared_mise" ] || ! (check_checksum "$shared_mise" "$mise_checksum") 2>/dev/null; then
    mkdir -p "$shared_dir"
    temporary_dir=$(mktemp -d "$shared_dir/download.XXXXXX")
    trap 'rm -rf "$temporary_dir"' EXIT HUP INT TERM
    asset="mise-v$mise_version-$platform"
    release="https://github.com/jdx/mise/releases/download/v$mise_version"
    printf 'Installing mise %s\n' "$mise_version"
    download "$release/$asset" "$temporary_dir/mise"
    check_checksum "$temporary_dir/mise" "$mise_checksum"
    chmod +x "$temporary_dir/mise"
    mv -f "$temporary_dir/mise" "$shared_mise"
    rm -rf "$temporary_dir"
    trap - EXIT HUP INT TERM
fi
if ! cmp -s "$shared_mise" "$mise_bin"; then
    # Another file system cannot take a hard link.
    ln -f "$shared_mise" "$mise_bin" 2>/dev/null ||
        { cp "$shared_mise" "$mise_bin.new" && mv -f "$mise_bin.new" "$mise_bin"; }
fi

"$mise_bin" trust --yes --quiet mise.toml
"$mise_bin" install task --locked --quiet

# This optional PATH entry forwards ordinary Task calls through the pinned runtime.
# The wrapper text is written out as is; its $ expressions run later, inside the wrapper.
# shellcheck disable=SC2016
task_command='#!/usr/bin/env sh
set -eu
repo_root=$(CDPATH='"''"' cd -- "$(dirname -- "$0")/../.." && pwd)
if [ "$#" -eq 0 ]; then set -- default; fi
exec "$repo_root/bootstrap.sh" "$@"'
if [ ! -f "$bin_dir/task" ] || [ "$(cat "$bin_dir/task")" != "$task_command" ]; then
    printf '%s\n' "$task_command" > "$bin_dir/task"
    chmod +x "$bin_dir/task"
fi

if [ "$#" -eq 0 ]; then set -- setup; fi
exec "$mise_bin" exec -- task "$@"
