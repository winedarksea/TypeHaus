# Type:Haus brand mark

## Why a star fort with a house

A star fort is pure geometry and precision engineering: every angle in its trace is
calculated, which pairs naturally with infrastructure as code. Putting a plain house
silhouette at its centre says "my home is my castle" without looking medieval. Drawn from
above, the mark reads as a drafting plan, the same view as the drawings Type:Haus produces.
It also reduces to a one-colour vector stamp, so it works in GitHub's dark and light modes
and on the compiled construction PDFs. Bauhaus color palette echoes the name similarity.

## Files

| File | Use |
| --- | --- |
| `logo-light.svg`, `logo-dark.svg` | The mark and wordmark, for light and dark backgrounds (the repo README) |
| `logo-mono.svg` | One colour, house included: stamps and PDFs |
| `mark.svg` | The mark without the wordmark |

The site favicon (`landing/favicon.svg`) and the app icons (`ui/public/icons/`) draw the
same fort as plan poché, the way a plan draws a cut wall: one solid rampart round a
pentagonal courtyard, a glacis line outside it, and a solid house. The logo's thin nested
lines blur together at 16 px; solid shapes don't.

## Editing it

Every file is generated, so don't edit the SVGs by hand. Change the numbers in
`scripts/brand_mark.py` (the fort and house) or `scripts/brand_wordmark.py` (the
letters), then run:

```
.venv/bin/python scripts/brand_mark.py --png
```

`--png` also renders the 180 px iOS touch icons. It needs Chromium, at the path named in
the script. After regenerating, rebuild `ui/dist` (`npm run build` in `ui/`).

Each shape is a filled polygon, not a stroke, so the mark is exact at any size. Proportions
are in units of R, the circumradius of the fort's curtain pentagon. The logo's three lines
are traced off the concept sketch. Each is an even stroke inside its own fort outline, and
every edge runs on a pentagram angle: faces at 36° to the bastion's axis, flanks at 18°,
curtains on a pentagon. The outer two lines share their faces, so the faces read as one
heavy stroke and the lines split apart at the flanks. The house is 0.70 R wide, raised
slightly because centred it looks low. The icons' bastions are a little shorter (1.38 R)
with flanks square to the curtain. Their house is centred, and its 36° roof runs parallel to
the courtyard's upper edges. The wordmark is built from stroked centrelines rather than a
font, so it renders the same everywhere and needs no font licence.

| Colour | Light | Dark |
| --- | --- | --- |
| Ink | `#1a1e26` | `#e8ebf0` |
| House | `#d9472f` | `#ef5a40` |
| Icon tile | `#f4f1ea` | |
