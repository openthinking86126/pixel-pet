#!/bin/sh
set -eu
mkdir -p build
cc -std=c11 -O1 -Wall -Wextra -Werror -fsanitize=address,undefined -Icore tests/core.c core/pet.c -o build/core-tests
build/core-tests
if [ "$(uname)" = Darwin ]; then
    cc -O2 -dynamiclib -Icore core/pet.c mac/bridge.c -o build/bridge.dylib
    python3 tests/link.py
fi
