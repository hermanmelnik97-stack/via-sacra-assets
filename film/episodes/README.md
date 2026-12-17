# Episodes

Each finished film keeps its script here so it can be rebuilt or used as a template.
Run everything with `PROJ=<project folder>`; the folder holds `vo/` (voice from `lines.json`), and gets `seg/`, `still/`, `timeline.json`, `audio.wav`.

| Episode | Script | Kind |
|---|---|---|
| Our Lady of Loreto | `../story.py` + `loreto/lines.json` | story scenes |
| O Emmanuel (O Antiphon, 23 Dec) | `o-emmanuel/shots.py`, `o-emmanuel/audio.py` | story scenes, organ pad |
| Thrones, the third choir | `../bestiary.py thrones` + `thrones/lines.json` | bestiary folios, choir drum |
| Info blocks | `../info.py` | vellum scroll |

Pipeline: `lines.json` → TTS (Kokoro `bm_george`, speed 1.07) into `vo/` → `shots.py` (writes `seg/*.mp4`, `timeline.json`) → `audio.py` → ffmpeg concat of `seg/` + `audio.wav`.
Check a frame first: `shots.py still <shot> <seconds>`.
