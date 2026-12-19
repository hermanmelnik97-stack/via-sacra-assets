# Via Sacra quick assembly

For an existing episode: `python film/build.py 003 video` (replace the episode number). For a narrow revision, keep its existing art and timing code and change the affected stage only.

For a new ordinary episode: copy [quick-example.json](quick-example.json), edit the script, scenes and cast, and run once:

```bash
# first run only
bash BOOTSTRAP.sh
source .venv/bin/activate
# everyday production
python film/quick.py plan.json --out build/my-episode
```

Outputs MP4, SRT and one contact sheet. Use `--preview` only if a particular composition needs approval. `--voice-dir DIR` reuses existing l0.wav, l1.wav etc. in shot order (matching text). `--catalog` lists asset IDs if needed. The established episode builder and bespoke illustrated layouts are still available for advanced scenes; use them when they already solve the task. Do not migrate existing episodes just to use JSON.

## Plan

* `name`: output filename, letters/numbers/underscore/hyphen.
* `cast`: name -> head and body IDs, optional arms (F/B), halo, wings, hold; or asset path for ready-made characters. The original Kit chooses calibrated attachment, scale, and layering. Define a character once.
* `shots`: text (approved verbatim narration), optional title, background, layout, border, beat and items. Items refer to an actor or asset, with centre x/y and height h in 1080x1920 pixels; base:true anchors the bottom, flip mirrors, rot rotates, max_w limits width, gold tints. Use existing assets first.
* Layouts: full, plate, portrait, pair, triptych, wheel (rank 1–9). Portrait/pair/triptych accept one/two/three actors or assets. Full-page scenes are the default, with at least 67% of running time; more is welcome. Other layouts and artwork in the established studio remain available via numbered templates. New JSON scenes are held illustrations with cuts and timed captions.
* Backgrounds: paper, gold, sky, land, sea, interior, wine, jade, blue. Borders: classic, vine, roses, plumes, mosaic, braid, pearls, ivy, diamonds, laurel, scroll.

## Rhythm

Divide the approved script at meaningful visual and spoken beats. Mark hook, story, turn, cta or continue. The voice-16 renderer uses measured speech duration and inserts natural gaps after each beat (.75/.28/.55/.9/.10 seconds respectively). Mark the shot before a major change as turn, and give the last story shot a longer pause before the CTA. Use performance for spoken punctuation without changing the displayed script. Optional speed, pause, clause_pause and sentence_pause override the defaults. Use intentional punctuation, short phrases, and a slower reveal when appropriate. For a CTA intro use a preceding pause; for a final CTA leave room to end. Captions are proportional to word count by default; exact cues may be set as [{text, at:0}, {text, at:0.5}] (fractions of shot duration).
