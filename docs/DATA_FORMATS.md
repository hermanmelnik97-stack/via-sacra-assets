# Data formats and how to refresh them

## `data/fits.tsv`: head placement, one row per saved head+body pair
Tab separated, `#` lines are comments.
`head  body  dx  dy  scale  rot  over`
- `dx, dy` in body units H, relative to the collar notch; `dy` is added to the 0.30 H neck baseline (see COMPOSITION_RULES section 3).
- `scale` multiplies the 1.45 H head height. `rot` degrees about the bottom centre of the head image. `over` 1 = head drawn over the body.
- 166 rows, 79 distinct heads, 99 distinct bodies (export of 2026-12-10).

## `data/arm_fits.tsv`: arm placement, two rows (F and B) per saved pair with arms
`head  body  slot  arm_id  x  y  s  front  flip  rot`
- `slot` F = right arm (viewer-left), B = left arm (viewer-right). `x, y` in H from the collar notch, `s` size multiplier,
  `front` 1 = in front of body, `flip` 1 = mirrored (only legal for `both` arms), `rot` degrees.
- 73 pairs. Older saves from before the right/left logic existed are not included (their arm semantics differ).

## `data/arm_tags.json`
`{ "arm2-long-down-a": {"side": "R", "both": true}, ... }`. `side` is `R` or `L` (a missing tag means `R`), `both` allows mirroring.

## `data/tag_overrides.json`
Corrections Herman made in the Workshop on top of `workshop/tags.json`: `{"bodies": {name: {...}}, "heads": {name: {...}}}`.
Fields: bodies `sex` `role` `robe`; heads `sex` `grot` `hat`.

## `workshop/*.json`
- `index.json`: `heads` (144 names), `bodies` (172), plus legacy `outfits`, `hands`.
- `bodies.json`: `{name: {w, h, neck: [x, y], H}}`, see COMPOSITION_RULES section 1.
- `arms.json`: `{arm_id: {w, h, ref, notint?}}`. `ref` is the reference height used for scaling (all arm images are scaled by `2.9 H / ref * s`).
- `tags.json`: `{bodies: {name: {sex, role}}, heads: {name: {sex, grot, hat}}, rules: {...}}`.

## Refreshing the data after Herman works in the Workshop
The Workshop artifact (https://claude.ai/artifact/14gCeQddaqkgz3uox1hxN5, owner Herman) stores everything in its database:
collection `fits` (document id `head__body`) and collection `tags` (ids `a_<arm>`, `b_<body>`, `h_<head>`).
Claude with the artifact tools can read them (`db_list`) and rewrite `data/fits.tsv`, `data/arm_fits.tsv`, `data/arm_tags.json`
and `data/tag_overrides.json`, then commit. A fit document that has an `arm`/`back` object with a `flip` field is the new format; documents
with `parts` or without `flip` are old formats and only their head part is used.

Document fields: `head, body, dx, dy, scale, rot, over, arm{id,x,y,s,rot,front,flip,tint,raised}, back{...}`.

## `data/props_meta.json`: what each prop is and how it goes into a scene
Key `category/name` (images in `kit/props/<key>.png`, web copies in `workshop/props/<key>.webp`, index `workshop/props.json`).
`{group: env|hand|interior, role, fh, tags, grip?, front?, wscale?}`. Roles and meanings are in the docstring of `rig/props/classify.py`,
which generates the file: edit the rules there and rerun. `grip` [u, v] in fractions of the image (u = null: centre of the shaft at height v),
`front` 1 = drawn over the hand. `fh` is in heights of a standing figure.

## `workshop/arms.json` `hand`
Hand point [x, y] in arm-image pixels, found by `rig/props/hands.py` (skin farthest from the shoulder). Held props are anchored there.
