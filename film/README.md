# Making the short

Run from the project root on macOS with Blender 5.2, FFmpeg, Python, Pillow, NumPy and the Xcode command line tools. The shell script writes all 384 frames into build/frames. Allow several GB of free space.

```sh
sh tests/run.sh
bash mac/build.sh
"build/Pixel Pet.app/Contents/MacOS/PixelPet" --check
bash film/render.sh -a
python3 film/score.py
python3 film/compose.py
```

Use `bash film/render.sh -f 1,72,134,253,381` for a contact pass. The Blender stage is saved as build/PixelPet.blend with blank tracked screens. The compositing script projects the app artwork and actual RGB565 renderer onto the camera-tracked panels, adds illustrative light effects, mixes the original score and writes build/Pixel-Pet.mp4. The app's preview window is restaged for the film. Play and Nap are triggered on a timeline. USB transfers commands, not video. The public build uses a plain title. The optional PET_LOGO environment variable enables the original custom header with a local image supplied separately.

Dot's Blender source is assets/Dot.blend. Recreate it by running `blender -b --factory-startup -P make.py` inside a working copy of assets. Poses use frames 1, 53 and 168 rendered at 32 percent as transparent PNG files, named idle, blink and flick. Run tools/sprites.py after changing them and rebuild both apps.
