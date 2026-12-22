"""Rasterise chosen sheets of a printed set, in colour and gray, for a proof review.

    .venv/bin/python scripts/print_proof.py houses/catlin/out/permit_set_24x36.pdf \
        --sheets A-102 A-602 --out /tmp/proof [--dpi 100] [--gray-only] [--jobs 2]

Reads the manifest ``haus print`` writes beside the PDF. Needs poppler's ``pdftoppm``.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def render(pdf: Path, page: int, stem: Path, dpi: int, gray: bool) -> Path:
    subprocess.run(["pdftoppm", "-png", "-singlefile", "-r", str(dpi), "-f", str(page),
                    "-l", str(page), *(["-gray"] if gray else []), str(pdf), str(stem)],
                   check=True)
    return stem.with_suffix(".png")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--sheets", nargs="*", help="sheet numbers; default every sheet")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--dpi", type=int, default=100)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--gray-only", action="store_true")
    args = ap.parse_args()

    listed = json.loads(args.pdf.with_suffix(".json").read_text())["sheets"]
    pages = {row["number"]: row["page"] for row in listed}
    chosen = args.sheets or list(pages)
    if missing := [number for number in chosen if number not in pages]:
        ap.error(f"not in this set: {', '.join(missing)}")
    args.out.mkdir(parents=True, exist_ok=True)
    modes = (True,) if args.gray_only else (False, True)
    work = [(args.pdf, pages[n], args.out / f"{n}{'-gray' if g else ''}", args.dpi, g)
            for n in chosen for g in modes]
    with ThreadPoolExecutor(args.jobs) as pool:
        for path in pool.map(lambda item: render(*item), work):
            print(path)


if __name__ == "__main__":
    main()
