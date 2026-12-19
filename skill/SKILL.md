---
name: via-sacra-figures
description: Build medieval-manuscript style figures and whole scenes (figures holding props, angels with wings, saints with halos, landscapes, towns, church and hall interiors) from the Via Sacra kit, frame by frame for films, book pages and the Via Sacra site.
---

# Via Sacra figures and scenes

**Video production:** use the repository's film/QUICK.md and AGENTS.md. Assemble via a single JSON plan or an existing numbered episode. The Kit already applies learned attachments; do not re-study the figure rules for each video. Run one assembly and one final review. The detailed figure instructions below are for figure/engine authoring and troubleshooting.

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

## Films · 1080 × 1920, 24 fps

Read `film/STUDIO.md`, `film/studio/policy.json` and `film/episodes/README.md` before production. Start from numbered template 001 (story), 002 (comparison) or 003 (angelic orders). Preserve approved scripts and hooks. Verify factual claims for new scripts. Keep one CTA.

- Use the single approved narrator **16 · Lewis Subtle** in `film/studio/voice.py`. Never substitute a legacy example voice. Run `python film/build.py 003 video --models /path/to/kokoro` with local v1.0 model and voices. See the production guide for setup.
- Treat min_fullscreen_share as a configurable lower bound on time. Give story art as much space as needed. Vary the other pages with the composition library and meaningful manuscript inserts. Use Thrones paper, ink and initials. For angel ranks use the wheel in 003. Set rank, intro and cue for the narration. Retire the drum for new episodes. Avoid duplicate frames, meaningless detail crops, floating props, overly smooth vector art, blurred enlargements and striped columns.
- Run `python film/build.py 002 catalog` to see page options. Use `python film/build.py 003 check` and `python film/build.py 003 still` for preflight, substituting the episode number. Inspect every shot, especially hands, necks, halos and lettering. Check sound, duration and the final reveal after rendering.
