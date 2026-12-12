#!/bin/bash
set -eu
mkdir -p build/frames
blender -b film/board.blend --python-exit-code 1 -P film/studio.py -o "$PWD/build/frames/####" "$@"
