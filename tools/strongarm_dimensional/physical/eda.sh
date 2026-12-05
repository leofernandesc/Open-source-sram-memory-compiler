#!/bin/bash
set -e
docker run --pull=never --rm --network none --user "$(id -u):$(id -g)" --memory 2200m --memory-swap 2500m --cpus 1 -v "$PWD:/work" -w /work --entrypoint bash isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8 -c 'for bin in /opt/*/*/bin; do export PATH="$bin:$PATH"; done; export PDK_ROOT=/opt/pdks PDK=sky130A OMP_NUM_THREADS=1; exec "$@"' p2 "$@"
