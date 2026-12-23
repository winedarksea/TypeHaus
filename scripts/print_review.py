"""Compare two printed sets view by view, and write before/after pairs in colour and gray.

    .venv/bin/python scripts/print_review.py BEFORE.pdf AFTER.pdf --out DIR \
        [--views plan.main schedule.] [--dpi 60] [--all]

Pages are matched on the view ids in each set's manifest (the JSON ``haus print`` writes beside
the PDF), so a renumbered or regrouped sheet still meets its old self. The title strip is left
out of the comparison unless ``--all``. Needs poppler's ``pdftoppm``.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops

_STRIP_SHARE = 4.5 / 36.0   #: right edge of a sheet, border and title block
_FAINT = 24                 #: a pixel this little different is antialiasing


def pages(pdf: Path) -> tuple[dict[tuple[str, int], int], dict[int, str]]:
    """``(view id, nth page it is on) -> page``, and each page's sheet number."""
    at: dict[tuple[str, int], int] = {}
    seen: dict[str, int] = defaultdict(int)
    numbers = {}
    for row in json.loads(pdf.with_suffix(".json").read_text())["sheets"]:
        numbers[row["page"]] = row["number"]
        for view in row["views"]:
            at[view["id"], seen[view["id"]]] = row["page"]
            seen[view["id"]] += 1
    return at, numbers


def raster(pdf: Path, page: int, stem: Path, dpi: int) -> Path:
    out = stem.with_name(f"{stem.name}-{page}")
    subprocess.run(["pdftoppm", "-png", "-singlefile", "-r", str(dpi), "-f", str(page),
                    "-l", str(page), str(pdf), str(out)], check=True)
    return out.with_suffix(".png")


def changed_share(before: Image.Image, after: Image.Image, whole: bool) -> float:
    if before.size != after.size:
        return 1.0
    w, h = before.size
    box = (0, 0, w if whole else int(w * (1 - _STRIP_SHARE)), h)
    diff = ImageChops.difference(before.crop(box), after.crop(box)).convert("L")
    return sum(diff.histogram()[_FAINT:]) / (box[2] * box[3])


def side_by_side(before: Image.Image, after: Image.Image) -> Image.Image:
    """Stacked, before over after: a landscape pair reads larger that way."""
    pair = Image.new("RGB", (max(before.width, after.width), before.height + after.height + 8),
                     (200, 0, 0))
    pair.paste(before, (0, 0))
    pair.paste(after, (0, before.height + 8))
    return pair


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("before", type=Path)
    ap.add_argument("after", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--views", nargs="*", help="view ids, or prefixes ending in a dot")
    ap.add_argument("--dpi", type=int, default=60)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--all", action="store_true", help="count the title strip too")
    args = ap.parse_args()

    old, old_no = pages(args.before)
    new, new_no = pages(args.after)

    def wanted(view: str) -> bool:
        return not args.views or any(
            view.startswith(v) if v.endswith(".") else view == v for v in args.views)

    both = [key for key in new if key in old and wanted(key[0])]
    pairs: dict[tuple[int, int], list[str]] = defaultdict(list)
    for view, nth in both:
        pairs[old[view, nth], new[view, nth]].append(view)
    args.out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(args.jobs) as pool:
        def shots(pdf: Path, name: str, chosen: set[int]) -> dict[int, Image.Image]:
            def draw(page: int) -> tuple[int, Image.Image]:
                with Image.open(raster(pdf, page, Path(tmp) / name, args.dpi)) as image:
                    return page, image.convert("RGB")

            return dict(pool.map(draw, sorted(chosen)))

        shots_old = shots(args.before, "a", {a for a, _ in pairs})
        shots_new = shots(args.after, "b", {b for _, b in pairs})
    rows = []
    for (a, b), views in pairs.items():
        share = changed_share(shots_old[a], shots_new[b], args.all)
        label = f"{old_no[a]}" + (f" -> {new_no[b]}" if old_no[a] != new_no[b] else "")
        rows.append((share, label, views))
        if share > 0.0:
            pair = side_by_side(shots_old[a], shots_new[b])
            pair.save(args.out / f"{new_no[b]}__{old_no[a]}.png")
            pair.convert("L").save(args.out / f"{new_no[b]}__{old_no[a]}_gray.png")
    for share, label, views in sorted(rows, reverse=True):
        print(f"{share:7.2%}  {label:22} {', '.join(views[:4])}{' ...' if len(views) > 4 else ''}")
    for word, only in (("new", set(new) - set(old)), ("gone", set(old) - set(new))):
        for view, nth in sorted(only):
            if wanted(view):
                number = (new_no[new[view, nth]] if word == "new" else old_no[old[view, nth]])
                print(f"{word:>7}  {number:22} {view}" + (f" (page {nth + 1})" if nth else ""))
    print(f"{len(old_no)} sheets before, {len(new_no)} after; pairs in {args.out}")


if __name__ == "__main__":
    main()
