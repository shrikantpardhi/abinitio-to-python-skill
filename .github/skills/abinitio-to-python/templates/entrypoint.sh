#!/usr/bin/env sh
set -eu

: "${ENVIRONMENT:?ENVIRONMENT is required (e.g., dev, uat)}"
: "${CLUSTER:?CLUSTER is required (e.g., local, gt1ecsuat1)}"

export POLARS_MAX_THREADS="${POLARS_MAX_THREADS:-2}"
export TMPDIR="${TMPDIR:-/tmp/work}"

mkdir -p "${TMPDIR}"

exec python -m src.main "$@"
