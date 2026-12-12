#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
app="build/Pixel Pet.app/Contents"
mkdir -p "$app/MacOS" "$app/Resources" build/Pet.iconset
export MACOSX_DEPLOYMENT_TARGET=13.0
cp assets/{idle,blink,flick}.png "$app/Resources/"
for size in 16 32 128 256 512; do
  sips -z "$size" "$size" assets/idle.png --out "build/Pet.iconset/icon_${size}x${size}.png" >/dev/null
  sips -z "$((size*2))" "$((size*2))" assets/idle.png --out "build/Pet.iconset/icon_${size}x${size}@2x.png" >/dev/null
done
iconutil -c icns build/Pet.iconset -o "$app/Resources/Pet.icns"
cp mac/Info.plist "$app/"
cc -O2 -c -Icore core/pet.c -o build/pet.o
cc -O2 -c -Icore mac/bridge.c -o build/bridge.o
swiftc -O -import-objc-header mac/bridge.h mac/main.swift build/pet.o build/bridge.o -o "$app/MacOS/PixelPet"
codesign --force --sign - "build/Pixel Pet.app"
