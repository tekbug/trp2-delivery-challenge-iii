#!/bin/sh
# Runs the stage tests inside the sandbox's image, where there is no Docker and the builder is another user.
cd "$(dirname "$0")/.." || exit 1
docker run --rm --platform linux/amd64 -v "$PWD/tests:/app/tests:ro" -v "$PWD/twin:/app/twin:ro" -v "${BOX:-$PWD/harness/box}:/app/harness/box:ro" --entrypoint sh vdh/harness:sandbox -c \
  'pip install -q --root-user-action=ignore pytest && python -m pytest -q -p no:cacheprovider tests/test_stage.py '"$*"
