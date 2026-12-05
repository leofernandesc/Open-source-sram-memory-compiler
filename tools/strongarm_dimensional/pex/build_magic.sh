#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
d=build/phase3/sram8x8_magic_703
image=isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8
docker run --user 0:0 --rm --pull=never --cpus 1 --memory 1800m --memory-swap 2200m \
  -v "$PWD:/work" -w "/work/$d/src" --entrypoint bash "$image" -c '
  set -e
  sed -i "s|http://|https://|g" /etc/apt/sources.list
  apt-get update -qq
  apt-get install -y -qq --no-install-recommends tcl-dev tk-dev libx11-dev libxext-dev libreadline-dev
  setpriv --reuid="$1" --regid="$2" --clear-groups bash -c "
    set -e
    export CFLAGS=\"-O2 -std=gnu17 -m64 -fPIC -Werror=implicit-function-declaration\"
    ./configure --prefix=/work/build/phase3/sram8x8_magic_703/install --with-tcl=/usr/lib/x86_64-linux-gnu --with-tk=/usr/lib/x86_64-linux-gnu > ../configure.log 2>&1
    make -j1 > ../make.log 2>&1
    make install > ../install.log 2>&1
  "
' build-magic "$(id -u)" "$(id -g)"
