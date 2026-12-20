# Via Sacra · Production guide

Start with the three numbered episodes. Their English narration, shot code, cast, artwork, layout choices and audio cues are versioned together. The original O Emmanuel, Thrones and Loreto remain reference projects. For routine new work copy the closest numbered episode (see AGENTS.md). This longer guide is an optional reference for custom episode development.

## Clean build

Tested on Linux x86_64 with Python 3.12. Run `bash BOOTSTRAP.sh` at the repository root, then `source .venv/bin/activate`. Set PYTHON to select an interpreter. The installer uses apt on Debian/Ubuntu if system dependencies are missing. Other distributions need Python with venv and pip, GCC and libc headers, FFmpeg with libx264 and AAC, ffprobe, libcairo2, libsndfile1, curl, trusted certificates and sha256sum. The script downloads the [Kokoro models](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) into .models by default and verifies both digests. With KOKORO_DIR exported it uses that folder. Repeat runs reuse the models.

For manual setup and individual checks use the following commands in a virtual environment.

```bash
python -m pip install -r film/requirements.txt
python -m unittest discover -s film
python film/build.py 003 check
python film/build.py 003 still --shots 0 3 6 8 10 15
python film/build.py 002 catalog
python film/build.py 003 video --models /path/to/kokoro
```

Stills and the composition catalogue use measured timings and work offline without weights. Video synthesis expects local Kokoro v1.0 files kokoro-v1.0.onnx and voices-v1.0.bin in the same directory. Set KOKORO_DIR or pass --models. Keep weights, audio, generated frames and exports outside Git. The renderer stages dependencies in a temporary directory, builds the native compositor and writes results to build/<episode>/ or --out DIR/<episode>/. The video command regenerates narration and score, checks the resulting running times, and exports MP4, SRT and timing data. Preview samples are start, middle and late frames per shot. Check the actual final MP4 too.

## Art direction

* Let the story determine the shot. Use the whole area inside the outer ornament for encounters, gestures, landscapes, creatures and reveals. Use the lower parchment ribbon for legible narration. Keep the border steady through continuous action.
* The minimum share of full-screen running time lives in [studio/policy.json](studio/policy.json). It is a floor with no upper cap. A strong visual sequence can stay full screen as long as it needs. Count output frames, including pauses. The check reports a deficit and leaves the editorial choice of scenes intact.
* Vary the remaining compositions by meaning. A word study can sit above its image, a pair of alternatives can share a diptych, and an explanation can grow down the page. Put self-framed artwork on plates. Use a single whole panel for a complete illustration. Use detail windows only when each crop adds information. Never cover Eden with a floating quill or repeat fruit crops to fill space. Avoid extra arches around existing frames and bare thin-line blue layouts.
* Use the Thrones materials for vellum pages, mineral pigment, pen strokes and rubricated initials. See paper.py, info.py, bestiary.py and the Seraphim book.py. Use uncial headings and Fell roman or italic for reading. Let the ink appear in time with speech. Keep meaningful motion within the illustration. Prefer direct cuts at narrative beats.
* Exclude striped columns from all new scenes. Use windows, sky or negative space when sufficient. Preserve original kit artwork for people and creatures. For large props paint at output scale, use grain, irregular contours and hatching. Check trees, houses, halos and mandorlas at phone size and at 100%. Inspect neck joins, halo centres, hand grips and moving arm pivots, including mirrored figures.

## Templates and shot plans

| Template | Use |
| --- | --- |
| [001 Nicholas](episodes/001-nicholas) | Multiple people, coordinated arms and props, house, night, weather, sisters, halos |
| [002 Forbidden fruit](episodes/002-fruit) | Garden, comparison, etymology, book plates and layout gallery |
| [003 Seraphim](episodes/003-seraphim) | Full-height scenes, choir wheel, illustrated glosses, manuscript initials and a continuing series |

For a custom scripted episode only, copy the closest numbered folder to a unique number and slug. Edit script.txt and lines.json together. Keep the approved hook and wording. Optional performance punctuation affects speech only. Update timing.py, music.py, film.py, layouts.json, output metadata in merge.sh and the art stages in build.json. Episode-local files override shared studio files in the temporary build. For a new narration run studio/voice.py in the episode work directory containing policy.json, lines.json and vo/ with the model directory as its argument, then copy vo/dur.json into durations.json for previews. After a successful video render the same measurements are exported as dur.json. Do not copy previous word timings onto a changed script without checking.

Use one [composition, border] row per spoken line in layouts.json. For 001 and 002 use full for the large image. To change within a shot use ["full","ivy",0.75,"plates","scroll"]. The first layout covers the first 75% of this example. The catalogue shows 17 page compositions, plus gallery and predella for special detail studies. The ten custom borders are vine, roses, plumes, mosaic, braid, pearls, ivy, diamonds, laurel and scroll. Classic uses the Thrones surround on full images. Native retains a page's own frame. For 003 keep wings and gloss aligned with the page indices in book.py.

## Ten illustrated scenes

The shared renderer in studio/illuminations.py reads layouts.json before the episode fallback. Copy the corresponding episode art stages and adapt the scene text, cast and time cues to the script. Check stills before rendering. The numbered examples use zero-based shot indices.

| Layout | Reference | Purpose |
| --- | --- | --- |
| diagonal | 003 / 9 | Full scene with a descending figure and coal |
| wheel | 003 / 3 | Nine choirs with the featured choir at the centre |
| city | 001 / 9 | Full night skyline leading into the gift |
| sisters | 001 / standalone | Three figures on decorated gold |
| canopy | 002 / 12 | Full garden with emerging fruit |
| caritas | 003 / standalone | Four-lobed emblem of divine love |
| capital | 003 / 15 | Historiated initial |
| herbal | 002 / 6 | Illustrated comparison of three fruits |
| registers_gift | 001 / 15 | Action above and recipients below |
| margin_isaiah | 003 / 8 | Narration beside a figure in the margin |

For approved plates use ["sisters","mosaic"] in a suitable 001-style shot or ["caritas","pearls"] in 003. Both count as illustrated inserts. Keep the approved v6 timelines intact when previewing them. See [all ten plates](../GOLDEN_EXAMPLES.md) for standalone commands.

Use the wheel for new choir episodes. Set wheel.rank in build.json from 1 (Seraphim) through 9 (Angels), wheel.intro with / for a line break and wheel.cue in seconds from shot start when the name is spoken. Allow 0.54 seconds for the reveal plus time to read the name. The remaining eight figures appear clockwise in rank order. Keep the historical Thrones render reproducible.

## Narration and sound

The single production voice is **16 · Lewis Subtle**. Use British English. Keep Lewis timbre and blend Santa into the second half of the style vector according to policy.json. A plain Kokoro speaker name cannot reproduce the blend. The speech runner uses a per-line speed when supplied, otherwise the profile selects the pace. Preserve expressive pauses and check proper names. Align music and gestures to measured speech. Apply short fades to dialogue boundaries and use one continuous soundtrack to avoid clicks. Export 1080 × 1920, 24 fps, H.264 and 48 kHz AAC.
