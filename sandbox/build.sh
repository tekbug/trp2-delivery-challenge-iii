#!/bin/sh
# Builds the sandbox's image as vdh/harness:sandbox.
cd "$(dirname "$0")/.." || exit 1
[ -z "$(git status --porcelain -- harness router requirements.txt sandbox)" ] || echo "Not committed yet: the image will name a commit that it differs from." >&2
exec docker build --platform linux/amd64 --build-arg HARNESS_COMMIT="$(git rev-parse HEAD)" -f sandbox/Dockerfile -t vdh/harness:sandbox "$@" .
