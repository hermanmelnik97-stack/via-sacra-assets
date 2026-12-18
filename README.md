# Via Sacra assets: medieval character kit

**New agent?** Start with [AGENTS.md](AGENTS.md), [art direction](ART_DIRECTION.md), [reference frames](GOLDEN_EXAMPLES.md) and [review](QUALITY_CONTROL.md). Run `bash BOOTSTRAP.sh` followed by `source .venv/bin/activate`.

**Making a film?** Read the [production guide](film/STUDIO.md) and [episode index](film/episodes/README.md). Preview with `python film/build.py 003 still`.

A modular cut-out kit for building figures in the style of a 13th-century manuscript miniature, for the Via Sacra site, films and book pages.

- **144 heads** (with neck), **172 armless bodies** (standing and seated), **52 arms** (6 sleeve types, right and left).
- **Rules learned from 166 hand-placed figures** (head position/size/over-under, arm positions, pairing rules).
- **643 props** in 15 categories (`kit/props/`): saint symbols, liturgy and Passion, animals, birds and beasts, wings, weapons and tools, household, architecture and furniture, water, trees and plants, mountains, castles and churches, buildings by era, large houses, large ancient buildings.
- **`tools/scene.py`**: whole scenes (outdoor and interior) from figures and props, frame by frame for films: `Scene(spec).frame(t, cam)`.
- **`tools/assemble.py`**: assembles a figure headlessly, no browser needed.
- **`workshop/index.html`**: the interactive Workshop (also published as a Claude artifact) where Herman places and saves figures.

```
python3 tools/assemble.py render m-young-01 s3-01 out.png --seed 3
python3 tools/assemble.py random 12 out/ --sex m
python3 tools/assemble.py pairs --sex f --robe 0 --limit 20
python3 tools/assemble.py sheet out/
```
Needs Python 3, `pillow`, `numpy`.

Start with `docs/COMPOSITION_RULES.md` (the full rules), then `docs/DATA_FORMATS.md`. `skill/SKILL.md` is the ready-made Claude skill.

| Path | What |
|---|---|
| `kit/heads`, `kit/bodies`, `kit/arms2` | source cut-outs (PNG) and source sheets (`*-src`, `*-raw`) |
| `kit/props/<category>/` | props cut from the sheets in `kit/props-src/` (PNG, true alpha); names in `rig/props/labels.py` |
| `workshop/props/`, `workshop/props.json` | web-sized props (WebP, max 256 px) and index: `{cat/name: {cat, name, w, h, sheet, row, col}}` |
| `rig/props/` | props cutter: `export.py` cuts all sheets, `sheet.py` renders labelled contact sheets to `examples/props/`, `classify.py` writes `data/props_meta.json`, `hands.py` finds hand points |
| `examples/scenes/` | sample scenes made by `tools/scene.py auto` |
| `workshop/` | Workshop page, web-sized assets (`heads/`, `bodies/`, `arms/` WebP) and metrics JSON |
| `data/` | learned fits and tags exported from the Workshop database |
| `rig/` | cutting and styling scripts (`cut.py` alpha-component cutter, `stylize.py` ink/skin/fabric restyle) |
| `tools/assemble.py` | headless assembler |
| `docs/` | rules and data formats |
| `examples/` | sample output of `assemble.py random` |
