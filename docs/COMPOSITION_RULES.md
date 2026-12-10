# Composition rules: how a Via Sacra figure is assembled

This is the complete specification of the cut-out character kit. Everything here was learned
from Herman's hand-placed figures in the Workshop (166 head fits, 73 arm pairs, tags) and is
implemented in `tools/assemble.py` (headless) and `workshop/index.html` (interactive).
If this document and the code ever disagree, the code in `tools/assemble.py` wins; fix the document.

Style target: a 13th-century manuscript miniature. Brown ink outline (58,38,26), flat warm skin,
fabric texture inside garments. Every part is a transparent PNG/WebP cut from a GPT-drawn sheet,
so a figure is a stack of flat pieces, not a 3D rig.

---------------------------------------------------------------------------------------------

## 1. The parts

| Part | Count | Where | Notes |
|---|---|---|---|
| Heads | 144 | `kit/heads/<name>.png` (`workshop/heads/<name>.webp`) | ~248x320 px, **head with neck**, transparent. Names: `m-young-NN`, `m-mix-NN`, `m-old-NN`, `w-NN`, `w-expr-NN`, `grotesque-NN`, `child-NN`. 132 adult + 12 child. |
| Bodies | 172 | `kit/bodies/sN-MM.png` | **Armless**, neckless, standing and seated. Sheets s1 to s17. In every sheet except s1 (12 figures) figures 00-04 are standing, 05-09 seated. |
| Arms | 52 | `workshop/arms/arm2-<sleeve>-<pose>-<a|b>.webp` | 6 sleeve types, 12 poses. Restyled from Nano Banana sheets with `rig/stylize.py`. |
| Tags | | `workshop/tags.json` + `data/tag_overrides.json` + `data/arm_tags.json` | Sex, role, robe flag, hat, grotesque flag, arm side. |
| Learned fits | | `data/fits.tsv`, `data/arm_fits.tsv` | What a human decided. The automaton is just statistics over these files. |

Why armless and neckless bodies: arms and heads are the parts that vary most between shots, and a
body that already has them forces the same pose in every film. The body keeps its own collar;
the head's neck disappears under it.

### Body metrics: `workshop/bodies.json`
Per body: `w`, `h` (px), `neck` = [x, y] of the **collar notch** (the deepest point of the neckline,
found automatically as the deepest notch in the top profile), and `H` = the body's own unit
(median of figure height / 6.8 for its sheet). **Every offset in this document is in units of H**,
so one set of numbers works for tall and short bodies and for any output resolution.

---------------------------------------------------------------------------------------------

## 2. Layer order (back to front)

1. Left arm if it is set to "behind the body" (`front = 0`)
2. Right arm if it is behind
3. Head **if it goes under the body** (`over = 0`, the normal case, 64% of saved fits)
4. Body
5. Head **if over the body** (`over = 1`, 36%): used for bodies whose collar is high/wide, hoods, cloaks
6. Right arm if in front (default)
7. Left arm if in front (default)

The head goes UNDER the body in the normal case on purpose: the collar edge of the body then hides
the cut at the bottom of the neck. That is the whole trick of the neck join.

---------------------------------------------------------------------------------------------

## 3. Head placement

```
head_height  = 1.45 * H * fit.scale            # image of head + neck, bottom of neck is the anchor
head_width   = head.width * head_height / head.height
anchor.x     = body.neck.x + fit.dx * H
anchor.y     = body.neck.y + 0.30 * H + fit.dy * H     # 0.30 H: bottom of neck below the collar notch
draw         = rotate(fit.rot deg) about the anchor, image rect (-w/2, -h, w, h)   # rotation about bottom-centre
```

Defaults when nothing is known: `dx=+0.06, dy=-0.09, scale=1.36, rot=0`.

### What the 166 saved fits say (global medians)
- scale **1.38** (middle 80% of fits: 1.35 to 1.60). Herman enlarged the head on almost every body: the raw
  head is always too small for the body. Never use scale 1.0.
- dx **+0.09 H** (heads sit slightly to the viewer's right of the notch: bodies are drawn a little turned),
- dy **-0.11 H** (a bit higher than the 0.30 H baseline),
- rot 0 in 80% of fits; when not zero it is -6 to -15 degrees (tilt to the viewer's left), usually on old/grotesque
  heads and on bodies that lean,
- over = 1 in 36%.

### How the automaton decides (`Kit.auto_fit`)
1. Global norm = medians over all fits (only if >= 5 fits exist), using only fits where the head was actually moved for dx/dy.
2. Per-head norm: medians over that head's own fits (each head has its own natural offset, e.g. a head drawn tilted).
3. Per-body correction: on this body, how much did previous heads deviate from their own norm (dx, dy, scale ratio). Median of that.
4. `over`: majority vote of fits on this body; if the body has none, majority of its sheet (needs >= 2 fits); else 0.
5. Result = head norm + body correction.

Honest accuracy (leave-one-out over the 166 fits, `tools/assemble.py` logic):
median error 0.03 H in dx, 0.04 H in dy, scale error 0; 70% of predictions within 0.1 H of what Herman chose;
`over` correct 74% of the time. Many saved fits are "accepted the automaton's suggestion", so true accuracy on
completely new head/body combinations is lower than these numbers. Treat auto-fit as a very good first guess and
**look at every figure that matters** (hero shots) before using it in a film. For crowds the guess is enough.

---------------------------------------------------------------------------------------------

## 4. Pairing rules (which head may go on which body)

Exactly two rules plus the child exclusion. Herman cut the earlier, longer rule list because it was too much to manage.
Do not add rules without being asked.

1. **Sex must match.** A head tagged `m` goes only on bodies tagged `m` or `u` (unisex, 10 bodies); `f` on `f` or `u`.
2. **No grotesque head on a robe or vestment body.** Grotesque heads (38 of them: devils, jesters, caricatures, ugly old
   faces; flag `grot`) never go on monk, nun, clergy, bishop or other vestment bodies (flag `robe`, 24 bodies). A grotesque
   face on a priest is the one error Herman said would be a disaster.
3. Child heads (`child-NN`, 12) are never placed on adult bodies. There are no child bodies yet.

Everything else is allowed. In particular roles are **not** enforced: a royal body may take a peasant head. Hats are
data only (`tags.json: hat`), not a rule.

Tags can be corrected by Herman in the Workshop (right-click / two-finger tap on a tile). Corrections live in the
Workshop database (collection `tags`) and are mirrored in `data/tag_overrides.json` and `data/arm_tags.json`.
When a new batch of tags is exported, replace those files wholesale.

`robe` defaults to true for bodies whose role is `monk`, `clergy` or `nun`, unless overridden.

---------------------------------------------------------------------------------------------

## 4b. The tag vocabulary

- Body `sex`: `m` `f` `u`. Body `role`: `holy` (biblical/saint, 34), `common` (42), `royal` (24), `soldier` (22), `ancient` (18),
  `monk` (14), `clergy` (8), `poor` (8), `nun` (2). Body `robe`: derived, see above.
- Head `sex`: `m` `f` `child`. Head `grot`: bool. Head `hat`: `none` `cap` `hood` `veil` `nunveil` `eastern` `jester` `tonsure`
  `demon` `coif` `pilgrim` (informational).
- Legacy tag `sacred` appears in `tag_overrides.json` (set to false on 22 bodies). It belonged to a rule that was removed; ignore it.

---------------------------------------------------------------------------------------------

## 5. Arms

Every figure has two arms, always. A figure with no arms looks broken; a figure with four looks worse.

### 5.1 Sides (never mirror by default)
- **Slot F = the figure's RIGHT arm. It is drawn on the viewer's left**, in front of the body, anchor at `x ~ -0.88 H`.
- **Slot B = the figure's LEFT arm, drawn on the viewer's right**, anchor `x ~ +0.80 H`.
- Each arm drawing has a side tag: `R` (default for untagged) or `L`, in `data/arm_tags.json`. 18 of 52 are `L`:
  all `open` poses, `wide-down-b`, `wide-downfist-b`, `wide-downopen-a/b`, `wide-fist-b`, `wide-low-b`.
- **An arm keeps its side.** A right arm goes to slot F, a left arm to slot B. Do NOT mirror an arm to the other side, because
  two mirrored copies of one arm look like a stamp. Different poses on the two arms are what give the figure dynamics.
- **Exception:** an arm tagged `both` may be mirrored (flip) to the other side. Only 4 are: `arm2-bare-down-b`, `arm2-long-down-a`,
  `arm2-short-down-a`, `arm2-wide-down-a`. `Kit.make_arm` raises an error when you try to mirror any other arm.

### 5.2 Poses and sleeves
File name: `arm2-<sleeve>-<pose>-<a|b>`. `a`/`b` are two drawings of the same pose (not left/right!).
- Sleeves: `long`, `wide` (bell sleeve), `short`, `tight`, `bare` (no sleeve, skin only), `mail` (chain mail).
- Poses: `down` (hanging), `downfist`, `downopen` (hanging with open hand), `low` (forearm raised a little), `fist` (hand at chest),
  `open` (open palm, reaching out). **Hanging** = `down`, `downfist`, `downopen`. **Raised** = `open`, `fist`, `low`.
- Native left arms: the `open` pose exists as a left arm in **every** sleeve; the `wide` sleeve also has left `down`, `downfist`,
  `downopen`, `fist` and `low`. So most figures get a raised left arm (gesture) and a hanging right arm. That is intended and looks
  natural: the right hand hangs, the left speaks.

### 5.3 Position per arm: `x, y, s, rot, front`
Anchor is the shoulder cap: `anchor = neck + (x, y) * H`. Image height = `2.9 * H * s` (`ARM_K`), and the image is drawn with its
left edge at `-0.28 * width` from the anchor so the shoulder cap sits on the anchor.

Learned defaults (medians of Herman's saves; per body if that body has a save, else global if >= 3 saves, else fallback):

| Slot | Pose class | x | y | s | front |
|---|---|---|---|---|---|
| F right | hanging | -0.88 | 0.06 | 1.12 | in front |
| F right | raised | -0.84 | 0.115 | 1.145 | in front |
| B left | hanging | +0.80 | 0.07 | 1.00 | in front |
| B left | raised | +1.07 | 0.173 | 1.00 | **behind the body** |

- **The right arm is made larger (s about 1.12 to 1.2).** Herman enlarged it on almost every body.
- **A raised left arm goes behind the body and further out** (x about 1.07). A hanging left arm may be in front or behind; either is accepted.
- Rotation (degrees, clockwise positive in image space): **right hanging arms lean 14 degrees outward**
  (`rot = +14` for an unflipped right arm, `-14` if flipped) because the drawings lean inward. Everything else `rot = 0`.
- The left (B) arm is rendered 20% darker (`brightness 0.8`): it is the far arm, in shadow.

### 5.4 Sleeve colour (`shoulder_color`, `tinted_arm`)
The arm is recoloured to the garment so the sleeve matches the dress:
1. Colour = per-channel median of body pixels in a window `0.35 H wide x 0.40 H tall` at `(neck.x - 0.1 H, neck.y + 0.3 H)`
   (alpha >= 250, brightness >= 70).
2. Recolour every non-skin, non-ink pixel: `skin = r>g>b and r-b>48 and r>150`; ink is dark (brightness <= 80).
   New colour = `target * min(1.3, brightness / median_brightness_of_sleeve)`. Hands and forearms (skin) stay untouched.
3. `bare` and `mail` arms (`notint` in `workshop/arms.json`) are never recoloured.

### 5.5 Random arms for a new pair (`Kit.random_arms`)
- Sleeve: the one already used on this body in saved fits; otherwise any of `long`, `wide`, `short`, `tight` that has both a right and a left
  candidate (never random `bare` or `mail`).
- Right arm: random among right (and `both`) arms of that sleeve; raised with 35% probability.
- Left arm: random among left (and `both`) arms of that sleeve; raised with 40% probability.
- Position from the learned table above.

### 5.6 What is not solved
- Arms are drawn as flat pieces on top of the body: a hand will not hold an object correctly unless the object is placed by hand.
- Only a few bent poses exist. Pointing, praying, both-hands-raised and carrying poses need new arm sheets.
- Left hanging arms exist only in `wide` sleeves (or via the 4 `both` arms). More `both` tags will add variety.

---------------------------------------------------------------------------------------------

## 6. Things that went wrong (so you do not repeat them)

- Heads placed by eye on neck-ful bodies never joined: bodies must be neckless, head under the collar.
- Whole bodies with arms drawn by GPT force the same gesture for every shot, so arms are separate.
- Bulk-ordering hundreds of GPT sheets through an agent into Drive/GitHub failed (size limits). Generation is done by Herman in the
  GPT chat, sheets are cut by `rig/cut.py` (alpha connected components) and committed.
- Mirroring one arm for both sides ("two identical left arms") was rejected by Herman.
- Too many pairing rules were rejected: keep only the two above.
- "It fits" claims made by eye were wrong several times. Verify by rendering and looking.

---------------------------------------------------------------------------------------------

## 7. Using it for films and book pages

1. Pick pairs: `python3 tools/assemble.py pairs --sex m --robe 0 --role holy`, or build explicitly with `Kit.render(head, body, fit=..., arms=...)`.
2. Render at `--scale 3` or higher: source heads are ~248x320 px, so for 1080p full-body figures upscale 2-3x and accept the soft edges, or ask Herman for
   re-generated sheets at higher resolution.
3. Output is a transparent PNG of the whole figure; place it on a background (parchment, stained-glass panel, gold leaf) in the video tool.
4. Motion: walking = slide the figure with a small vertical bob (no leg animation exists); a seated body can only sit. Kneeling is not covered.
5. For a recurring character keep `head`, `body`, `fit` and arms constant between shots; change only the pose arms and the background.
6. Show Herman a contact sheet (`tools/assemble.py sheet`) of the figures chosen before building a film around them.
7. When he corrects a figure in the Workshop it is saved to the database; export it again into `data/` (see DATA_FORMATS.md) so the next session learns it.

## Руки: одна и та же рука на обе стороны не ставится
Случайная раскладка берёт руку своей стороны (L/R по меткам), зеркальные «обе стороны» только если своей стороны с такой позой нет, и никогда не ставит один и тот же рисунок рукой на обе стороны. Старые сохранения, где левая рука это зеркальная копия правой, при открытии в Мастерской получают левую руку заново, а в `tools/assemble.py` их тоже стоит игнорировать.

## Left arms (Herman, 2026-12-10)
The 18 arms that were tagged `L` in the Workshop (`was: "L"` in `data/arm_tags.json`) are in fact RIGHT arms: used unmirrored in the left slot (B)
they look wrong in films. They are now tagged `side: R, both: true`, so the left slot (B) always gets a mirrored right arm. There are no native left arms in the kit.

Update, same day: mirrored right arms in the left slot also look wrong (Herman). Until proper left arms are drawn, films and `random_arms` leave the left arm out
(`LEFT_ARM = False` in `tools/assemble.py`): the mantle/robe covers that side and the figure reads naturally. The Workshop still has the left slot for manual work.

## Left arms

Left arms come only from `kit/arms-left/` (16 hand-made pieces: sleeve robe, tunic, rolled, bare, each in poses down, bent, fist, palm). Never make a left arm by mirroring a right arm or hand. Anatomy and the light direction break when a piece is flipped.
