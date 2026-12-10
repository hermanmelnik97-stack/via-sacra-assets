---
name: via-sacra-figures
description: Build medieval-manuscript style figures (heads, armless bodies, arms) from the Via Sacra kit, with Herman's learned composition rules, for films, book pages and the Via Sacra site.
---

# Via Sacra figures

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
No walking or kneeling bodies (slide with a small bob), few arm poses, source art is about 250 px wide (upscale 2 to 3x), objects in hands are placed by hand.
