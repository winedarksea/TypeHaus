# Type:Haus brand mark

## Why a star fort with a house

A star fort is pure geometry and precision engineering: every angle in its trace is
calculated, which pairs naturally with infrastructure as code. Putting a plain house
silhouette at its centre says "my home is my castle" without looking medieval. Drawn from
above, the mark reads as a drafting plan, the same view as the drawings Type:Haus produces.
It also reduces to a one-colour vector stamp, so it works in GitHub's dark and light modes
and on the compiled construction PDFs.

## Files

| File | Use |
| --- | --- |
| `logo-light.svg`, `logo-dark.svg` | The mark and wordmark, for light and dark backgrounds (the repo README) |
| `logo-mono.svg` | One colour, house included: stamps and PDFs |
| `mark.svg` | The mark without the wordmark |

The site favicon (`landing/favicon.svg`) and the app icons (`ui/public/icons/`) come from
the same source. The favicon uses a simplified mark: one heavy wall and a solid house, so
it still reads at 16 px.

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
are in units of R, the circumradius of the fort's inner pentagon, and were measured off the
concept sketch: bastion points at 1.44 R, flanks tilted 17° toward their bastion, a bold
double wall with a lighter inner line, and a house 0.70 R wide. The wordmark is built from
stroked centrelines rather than a font, so it renders the same everywhere and needs no
font licence.

| Colour | Light | Dark |
| --- | --- | --- |
| Ink | `#1a1e26` | `#e8ebf0` |
| House | `#d9472f` | `#ef5a40` |
| Icon tile | `#f4f1ea` | |
