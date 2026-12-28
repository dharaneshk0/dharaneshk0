# Proxie in orbit

The profile ships five WebP loops, a still for each loop and an animated SVG diagram. All the display files live in `../assets/`. GitHub can show them directly.

## Build the animations

The renderer uses Python 3.13 and an OpenGL 3.3 graphics context. Run these commands in PowerShell from the root of the repository.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r artwork/requirements.txt
.\.venv\Scripts\python.exe -B artwork/skyline.py
.\.venv\Scripts\python.exe -B artwork/projects.py
```

The first script renders the profile banner. The second renders the four project covers. Running either script replaces its output files in `assets/`. Append `--still` to either command to update only its still images.

## Change the artwork

- **Pilot and spacecraft** — `pilot.glsl` builds the hull, engines, helmet, face and cockpit from signed distance functions. Look in `placeCamera` for the flight path and in `face` for the wink and grin.
- **Project models** — `models.glsl` contains four scenes. The mode number selects the microphone, storage drives, code windows or globe.
- **Lighting** — `studio.glsl` traces camera rays, calculates shadows, and adds colored reflections and rim lighting. `scene.py` supplies the OpenGL context and downsamples each frame.
- **Skyline** — `skyline.py` draws the nebula, ringed planet and city, sets the typography and adds the moving waveform and engine glow. The 1440 × 612 banner runs at 24 frames per second for 4.5 seconds.
- **Project backgrounds** — `projects.py` draws the star fields, orbital tracks and Proxie waveform. Each 400 × 250 loop contains 72 frames and lasts 3.6 seconds.
- **Voice diagram** — edit `assets/voice-path.svg` directly. It uses CSS keyframes. The SVG and all five picture elements honor the reduced-motion preference.

[Space Grotesk](https://github.com/google/fonts/tree/main/ofl/spacegrotesk) and [IBM Plex Mono](https://github.com/google/fonts/tree/main/ofl/ibmplexmono) are bundled with their SIL Open Font License notices in `fonts/`.
