# Via Sacra — production

**Deliver the video first.** Copy the closest numbered episode into a new numbered folder and build it with `python film/build.py <number> video`: 014 for Bible stories and lives of saints (layered locations and cast), 011–013 for angelic choirs (studio/choir.py), 002 for comparisons. Do not copy/rewrite the engine, enumerate assets repeatedly, run the full test suite, or open every reference document for each video.

1. Use the approved script and hook. Skip prayers (they are stills/carousels). Set the cast once using the existing learned Kit and select scene layouts, assets and narrative beats. Reuse an existing episode when revising it.
2. Setup only if needed: `bash BOOTSTRAP.sh`, then activate .venv. Reuse Kokoro models. Voice 16 is the default.
3. One `still` pass, then one `video` render, then deliver. Confirm the final file has audible narration.
4. Rebuild only for a clear defect (cut-off figure, empty frame, missing sound); small polish waits for Herman's comments. Preserve unchanged art/audio and reuse cached assets where possible. No mandatory preview rounds, frame-by-frame audits, repeated test suites or speculative redesigns. Deliver the MP4 in this turn. If blocked, report the exact blocker promptly.

Art defaults: full-page scenes for at least 67% of runtime, the rest page compositions (arch, diptych, triptych, book, roundels). Every scene has depth: far, middle and near layers, figures larger than the scenery; never figures on a bare background. Use the learned neck/arm/halo placement. Keep parchment, painted textures and ink lettering. No striped columns, redundant arches or arbitrary decorative props. Use the correct infant/cherub assets. See ART_DIRECTION.md and GOLDEN_EXAMPLES.md only when a specific art question needs them.

Engine development and full diagnostics are separate tasks. Keep generated media and weights out of Git.
