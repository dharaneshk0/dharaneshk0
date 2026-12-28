# Inside the valley

The profile uses four animated SVG illustrations and one rendered 3D loop. All six display assets, including the still banner, live in `../assets/`. Viewing the profile requires no build step.

### Render the artwork

Use Python 3.13 with a graphics driver that supports OpenGL 3.3. From the repository root in PowerShell, run the following commands.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r artwork/requirements.txt
.\.venv\Scripts\python.exe -B artwork/valley.py
.\.venv\Scripts\python.exe -B artwork/icons.py
```

Running these scripts replaces the generated files in `assets/`. The first renders both banners. The second rebuilds only the illustrations and needs no GPU. To make a quick proof before rendering the whole loop, append `--still` to the `valley.py` command. This updates only `valley-still.webp`.

### Customize the scene

- **Robot** — `proxie.glsl` defines the body and face using signed distance functions. The camera, lighting, hand rotation and blink timing all live in the shader. The time variable spans one revolution per loop.
- **Camera output** — `scene.py` renders each pose offscreen at 1152 × 1152 and downsamples it for clean edges.
- **Landscape** — `valley.py` draws a seeded mountain skyline in `base()`. Change the name, type size and colors there. The `frame()` function animates the waveform, sky and light beneath the robot. Each group of three frames takes 125 milliseconds, giving 24 frames per second.
- **Project art** — `icons.py` contains the vector paths and keyframes. Each SVG uses its own reduced-motion media query. The README uses a picture source to request the still banner when the viewer prefers reduced motion.

The bundled [Space Grotesk](https://github.com/google/fonts/tree/main/ofl/spacegrotesk) and [IBM Plex Mono](https://github.com/google/fonts/tree/main/ofl/ibmplexmono) font files are distributed with their SIL Open Font License notices in `fonts/`.
