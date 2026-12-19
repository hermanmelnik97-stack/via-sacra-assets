# Production templates

See [build instructions and style rules](../STUDIO.md). Use voice 16 for new narration. The minimum full-screen time is configured in [policy.json](../studio/policy.json).

* [001 · Saint Nicholas](001-nicholas) · `python film/build.py 001 still`
* [002 · Forbidden fruit](002-fruit) · `python film/build.py 002 still`
* [003 · Seraphim](003-seraphim) · `python film/build.py 003 still`
* [011 · Dominions](011-dominions), [012 · Virtues](012-virtues), [013 · Powers](013-powers): the choir series on the shared toolkit `studio/choir.py` (scenes, folio pages, triads, the nine choirs as three tiers). A new choir episode needs only its film.py, lines, layouts and build.json.

# Reference projects

Each finished film keeps its script here so it can be rebuilt or used as a template.
Run everything with `PROJ=<project folder>`; the folder holds `vo/` (voice from `lines.json`), and gets `seg/`, `still/`, `timeline.json`, `audio.wav`.

| Episode | Script | Kind |
|---|---|---|
| Our Lady of Loreto | `../story.py` + `loreto/lines.json` | story scenes |
| O Emmanuel (O Antiphon, 23 Dec) | `o-emmanuel/shots.py`, `o-emmanuel/audio.py` | story scenes, organ pad |
| Thrones, the third choir | `../bestiary.py thrones` + `thrones/lines.json` | bestiary folios, choir drum |
| Info blocks | `../info.py` | vellum scroll |

Pipeline: `lines.json` → TTS (historical example settings only) into `vo/` → `shots.py` (writes `seg/*.mp4`, `timeline.json`) → `audio.py` → ffmpeg concat of `seg/` + `audio.wav`.
Check a frame first: `shots.py still <shot> <seconds>`.
