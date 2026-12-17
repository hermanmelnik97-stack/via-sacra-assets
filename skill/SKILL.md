---
name: via-sacra-figures
description: Build medieval-manuscript style figures and whole scenes (figures holding props, angels with wings, saints with halos, landscapes, towns, church and hall interiors) from the Via Sacra kit, frame by frame for films, book pages and the Via Sacra site.
---

# Via Sacra figures and scenes

Builds flat, manuscript-style characters by stacking a head, an armless body and two arms from the kit in
github.com/hermanmelnik97-stack/via-sacra-assets (public, branch `kit-assets`). The rules were learned from 166 figures Herman placed by hand,
so follow them exactly. Do not improvise placements by eye.

## Setup
1. Get the repo: `git clone -b kit-assets https://github.com/hermanmelnik97-stack/via-sacra-assets` (or use the attached copy). `pip install pillow numpy` if missing.
2. Read `docs/COMPOSITION_RULES.md` fully before the first figure; `docs/DATA_FORMATS.md` when touching data.

## Build a figure
- Valid pairs: `python3 tools/assemble.py pairs --sex m --robe 0 --role holy`
- One figure: `python3 tools/assemble.py render <head> <body> out.png [--seed N] [--scale 3] [--arm-right ID --arm-left ID]`
- Many: `python3 tools/assemble.py random 12 outdir/ --sex f`, then `sheet outdir/` for a contact sheet.
- From Python: `from assemble import Kit; Kit().render(head, body, seed=1).save('x.png')`.

## Props: three groups (`data/props_meta.json`, 643 cut-outs in `kit/props/`)
- **env** (371): mountains (`far`), hills, buildings, trees, plants, water, animals, birds, fabulous beasts.
- **hand** (156): `pole` (crozier, staff, spear, processional cross, banner), `blade` (sword, axe, hammer), `small` (book, chalice, rosary, lantern, basket),
  plus `wings` (36, worn on the back) and `halo`.
- **interior** (116): `wall` (arches, columns, doors, windows, niches), `feature` (altar, fireplace, pulpit), `seat` (throne, chair, bench), `furniture`, `floor` (small things).
- `fh` = height in standing-figure heights; `tags` = who it suits (holy, clergy, monk, soldier, royal, common, poor, ancient, angel, saint, passion).
  Regroup or resize in `rig/props/classify.py` and rerun it.

## A figure holding things
**Herman's rule: no hand-held props by default.** A figure holds something only when the story needs it (a saint's known attribute, a pilgrim's staff). Otherwise leave `hold` empty. Random/auto layouts in the Workshop are the only place props are dropped by chance, for training.

`Kit().render(head, body, hold={'F': 'liturgy-passion/crozier', 'B': 'liturgy-passion/gospel-book'}, wings='wings/wing-spread-a-gold', halo=True)`.
F = right hand (viewer-left), B = left hand. The grip lands on the hand point found on each arm (`arms.json` `hand`); long poles stand on the ground,
small things are drawn over the fingers, shafts under them.

## Scenes for films (`tools/scene.py`)
- **Herman's rule: characters are bigger than the scenery and stand in front of it, so they never melt into it.** Built into the renderer:
  figures 0.62 of frame height at the smallest depth; every prop scaled by `decor` .72; no building, tree, beast or furniture taller on screen
  than `decor_cap` .85 of a front figure (mountains, hills, water and the room wall are backdrop); far layers fade toward the background colour;
  figures cast a soft ground shadow. Keep these defaults when hand-writing a spec.
- Auto: `python3 tools/scene.py auto outdoor out.png --seed 3 --theme medieval|ancient|desert|sea|holy --roles angel,saint,clergy`
  and `auto interior out.png --theme church|hall|study|home` (seated figures get a throne, chair or bench behind them). A `.json` beside the PNG is the editable spec.
- Film code: `sc = Scene(spec); rgb = sc.frame(t, {'x': pan, 'y': 0, 'zoom': z})` returns a numpy frame. Layers have depth (0 front, 1 far),
  parallax 1 - 0.8 depth, and `anim` (`bob`, `sway`, `walk`, `drift`). Move or hide any layer between frames: `sc.el('fig0')['x'] += .01`, `['hidden']`, `['fade']`.
- Quick check: `python3 tools/scene.py film spec.json out.mp4 --seconds 6 --pan .12 --zoom 1 1.12` (about 2.3 s of rendering per second of 1080p).
- Hand-off to another renderer: `python3 tools/scene.py layers spec.json dir/` = background + one PNG per layer + `layers.json` placements.
- Backgrounds are painted in code (gold leaf, lapis with stars, sky, parchment; ashlar wall and tiled floor); replace `sc.bg` with your own if the film has one.

## Rules in one screen (details in the docs)
- Head goes UNDER the body (collar hides the neck cut) unless the learned fit says `over`. Head height 1.45 H x scale (about 1.38), anchored 0.30 H below the collar notch. All offsets are in H units from `workshop/bodies.json`.
- Pairing: head sex must match body sex (`u` bodies accept any); no grotesque head on robe/vestment bodies; no child heads on adult bodies. Nothing else is enforced.
- Two arms always. Right arm = slot F on the viewer's left, usually hanging, enlarged ~1.12. Left arm = slot B on the viewer's right, raised ones go behind the body and further out, drawn 20% darker.
- Never mirror an arm to make the other side, except arms tagged `both` (`data/arm_tags.json`). Different poses on the two arms are intended.
- Sleeves are recoloured to the garment colour sampled under the shoulder; bare and mail arms are not.
- Auto-fit is a very good first guess (median error 0.03 to 0.04 H), not a guarantee: look at every important figure and show Herman a contact sheet before a film depends on it.

## Working with Herman
He writes Russian/Ukrainian, wants results and decisions, not option lists, and checks by looking at images. He corrects figures in the Workshop artifact
(https://claude.ai/artifact/14gCeQddaqkgz3uox1hxN5); those corrections live in its database. Re-export them into `data/` (see DATA_FORMATS.md) so placements keep improving.

## Limits
No walking or kneeling bodies (slide with a small bob), few arm poses, source art is about 250 px wide (upscale 2 to 3x), objects in hands follow the hand point but do not rotate with the arm; props are icons about 150 to 300 px tall, fine up to about half the frame height.

## Films (vertical 1080x1920, folder `film/`)

- **Finished episodes** `film/episodes/`: scripts and narration of every film made so far (Loreto, O Emmanuel, Thrones). Start a new film by copying the closest one; see `film/episodes/README.md`.
Two styles in one film, joined by straight cuts (never gold-screen or iris links):
- **Story scenes** `film/story.py`: figures from the kit on painted backgrounds, caption plate, `build_shots()` lists the shots. Arms come from Herman's saved fits (`ARMS` per body); never mirror an arm unless tagged `both`.
- **Info blocks** `film/info.py`: one vellum scroll, camera slides down it, rubric divider between pages; text, numbers, timelines, diagrams, quotes written on with a pen wipe. Materials in `film/paper.py` (vellum, pen ink, mineral pigment). Fonts: uncial titles, Fell italic captions.

Run, from an empty project folder:
1. `pip install --break-system-packages numpy opencv-python-headless pillow soundfile`
2. Voice: English Kokoro `bm_george`, speed 1.07. Get the library with the lemo-opuscar skill (`setup.sh` then `setup.sh deps voice`), write `lines.json` like `film/example_lines.json`, run `python core/tts/tts.py lines.json vo` from the library (its venv).
3. Edit `build_shots()` in a copy of `story.py` (and the panels in `info.py`), then `PROJ=. python3 story.py still <shot> <sec>` to check stills, `PROJ=. python3 story.py all` to render, `PROJ=. python3 audio.py`, then concat `seg/s*.mp4` with `audio.wav` in ffmpeg. Info: `OUT=. python3 info.py video`.
4. Check facts before writing lines; look at a still of every shot before the full render. One CTA at the end, no prices.
