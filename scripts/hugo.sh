#!/usr/bin/env bash
# Fixed-version Hugo Extended local wrapper using the local Docker image ghcr.io/gohugoio/hugo:v0.166.0.
set -euo pipefail

IMAGE="ghcr.io/gohugoio/hugo:v0.166.0"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if ! docker image inspect "$IMAGE" >/dev/null 2>&1; then
  echo "Missing local Docker image ${IMAGE}. Pull or load ${IMAGE} before running." >&2
  exit 1
fi

if [ "${1:-}" = "server" ] || [ "${1:-}" = "serve" ]; then
  shift
  exec docker run --rm --tmpfs /tmp -p 1313:1313 -v "$ROOT":/src -w /src "$IMAGE" server --bind 0.0.0.0 "$@"
fi

exec docker run --rm --tmpfs /tmp -v "$ROOT":/src -w /src "$IMAGE" "$@"
