# toon-blender-scripts

Blender scripts that render 3D scenes and characters for **Toon Studio**, a closed-source program that makes 2D and 3D cartoon films from chat requests.

**Licence: GNU GPL v3 or later** (see `LICENSE`).

## Why this is a separate GPL repo

These scripts use Blender's Python API (`bpy`). Blender's own FAQ says: "If you share or publish Python scripts they have to be made available licensed as GNU GPL as well, if they use Blender Python API calls" (https://www.blender.org/support/faq/, https://www.blender.org/about/license/). So they are published here under the GPL. Toon Studio itself is a separate program. It runs Blender as a separate process (`blender -b -P script -- key=value`), gives it JSON files, and reads PNG files back. It does not link to or import these files, and these files import nothing from Toon Studio. Blender itself is not included here: it is downloaded from blender.org. Images and videos you render are yours.

## What is in it

| File | What it does |
|---|---|
| `scene3d.py` | Renders a scene from a scene JSON: set, props, characters, camera shots, lights, optional flat/outline look. |
| `char3d.py` | Builds one character from a spec JSON and renders a still or an animation. |
| `kits3d.py` | Builders for parametric props ("kits"). The kit recipes are passed in as a JSON file (`kits=FILE`). Without it, only the built-in props exist. |
| `scenes/*.py` | Stand-alone example scenes (park, streets, short film). Assets come from `assetmap.py`: by default the pinned CC0 set the Toon Studio app downloads into `$TOON_SCENE_ASSETS` (`city/` and `char/` from KayKit, `ph/` models, `tex/` textures and `sky.hdr` from Poly Haven). No Quaternius file is needed. Quaternius animals appear only if you point `$TOON_QUATERNIUS` at a folder you supplied yourself. Run on a machine with the full set: park, street, street_v2, street_night rendered a still, and render_film shot 1 two frames (5 Dec 2026). Not run: the full render_film shots 2 and 3. |
| `examples/` | A scene, a character and two kit recipes to try everything. |
| `selftest.py` | Renders the example scene and character and checks that PNGs appear. |

## Run it on its own

1. Install Blender 4.2 LTS from https://www.blender.org/download/ (tested with 4.2.9).
2. `python3 selftest.py /path/to/blender`
3. Or by hand: `blender -b -P scene3d.py -- scene=examples/scene_example.json kits=examples/kits_example.json here=. out=/tmp/f_ w=320 h=180 spp=8 still=0.5`

Rigged characters (glTF with an armature): a character with `"rig":{"glb":"/path/Knight.glb"}` is imported, its named clips (Idle, Walking_A, Running_A, Cheer, ...) play through Blender's NLA across each action's time range, and a walk or run is speed-matched to the distance it covers (planted-foot speed measured on the clip). `"clips":{"walk":"<action name>"}` inside `rig` maps walk/run/idle/... to the file's own action names. Each clip gets a preflight (frames, loop seam, lowest-foot height range) printed and written by `probe`. `probe=FILE` writes foot and root positions per frame instead of rendering. Only use glTF files whose licence lets you ship them (the Toon Studio program only accepts a hash-pinned CC0 list).

Options: `probe=FILE`, `w`, `h`, `spp`, `step`, `fps`, `engine=EEVEE`, `device=GPU`, `flat=1`, `alpha=1`, `outline=1`, `still=SECONDS`.

## Version

See `VERSION`. Toon Studio checks the files it downloads against a SHA-256 it was built with.
