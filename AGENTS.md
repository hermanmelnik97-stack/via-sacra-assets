# Via Sacra — production

**Deliver the video first.** For normal production use the existing episode builder or the JSON assembly workflow in [film/QUICK.md](film/QUICK.md). Read that short guide once. Do not copy/rewrite the engine, enumerate assets repeatedly, run the full test suite, or open every reference document for each video.

1. Use the approved script and hook. Skip prayers (they are stills/carousels). Set the cast once using the existing learned Kit and select scene layouts, assets and narrative beats. Reuse an existing episode when revising it.
2. Setup only if needed: `bash BOOTSTRAP.sh`, then activate .venv. Reuse Kokoro models. Voice 16 is the default.
3. Render once. Inspect the contact sheet and sample the actual audio, especially hook, topic turns and CTA. The exporter checks decodability and speech signal. For existing episode builds verify that the final file includes audible narration.
4. Fix only defects relevant to the request. Preserve unchanged art/audio and reuse cached assets where possible. No mandatory preview rounds, frame-by-frame audits, repeated test suites or speculative redesigns. Deliver the MP4 in this turn. If blocked, report the exact blocker promptly.

Art defaults: full-page scenes for at least 67% of runtime (a floor, not a quota); use varied grids and borders for meaningful comparisons. Use the learned neck/arm/halo placement. Keep parchment, painted textures and ink lettering. No striped columns, redundant arches or arbitrary decorative props. Use the correct infant/cherub assets. See ART_DIRECTION.md and GOLDEN_EXAMPLES.md only when a specific art question needs them.

Engine development and full diagnostics are separate tasks. Keep generated media and weights out of Git.
