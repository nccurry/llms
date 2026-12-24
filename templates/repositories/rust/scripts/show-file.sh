#!/usr/bin/env bash
set -euo pipefail

main() {
  case "${1:-}" in
  -h | --help)
    printf '%s\n' 'Usage: show-file.sh [--] PATH'
    return
    ;;
  --) shift ;;
  -*)
    printf '%s\n' 'Usage: show-file.sh [--] PATH' >&2
    return 2
    ;;
  esac
  if (($# != 1)); then
    printf '%s\n' 'Usage: show-file.sh [--] PATH' >&2
    return 2
  fi
  cat -- "$1"
}

main "$@"
