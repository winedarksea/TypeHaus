"""Contact sheet of the species shapes: 3 variants, side on and from eye level, triangles counted.

    .venv/bin/python scripts/plant_contact_sheet.py --habit oval-sedge,palm-sedge --out a.png
    .venv/bin/python scripts/plant_contact_sheet.py --line-up --out all.png   # one true scale

Shapes are the catalog's (``library/plants.py``); a habit no type names yet is an error.
"""

from __future__ import annotations

import argparse
import math

from PIL import Image, ImageDraw

from typehaus.library.plants import PLANT_MATERIALS, PLANT_TYPES
from typehaus.resolve.plant_habits import HABIT_BUILDERS, HABIT_TRIANGLE_BUDGET
from typehaus.resolve.plant_models import VARIANTS, build_prototype, role_colors

_SS = 3                                   # supersample
_LIGHT = (0.45, -0.55, 0.70)              # over the viewer's right shoulder (viewer at -y)
_MATERIALS = {m.tag: m for m in PLANT_MATERIALS}
_BACKGROUND, _GROUND = (232, 236, 238), (196, 186, 164)


def _faces(ptype, k: int, x0: float = 0.0):
    """World-inch triangles with their lit colours: ``(points, normal, rgb, two_sided)``."""
    colors = role_colors(ptype, _MATERIALS)
    spread, height = ptype.mature_spread.inches, ptype.mature_height.inches
    for part in build_prototype(ptype, k).parts:
        rgb = [int(colors[part.role].lstrip("#")[n:n + 2], 16) for n in (0, 2, 4)]
        for tri in part.triangles:
            unit = [part.positions[i] for i in tri]
            yield ([(x * spread + x0, y * spread, z * height) for x, y, z in unit], rgb,
                   part.two_sided, sum(p[2] for p in unit) / 3.0)


def _draw(image, box, faces, eye, scale: float, centre_x: float, ground_y: float) -> None:
    """Painter's algorithm. ``eye`` None is orthographic from -y; else ``(distance, height)``."""
    draw = ImageDraw.Draw(image)
    placed = []
    for points, rgb, two_sided, shade in faces:
        a, b, c = points
        u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        size = math.sqrt(sum(q * q for q in n)) or 1.0
        n = [q / size for q in n]
        if eye is None:
            screen = [(x, z) for x, _, z in points]
            depth = sum(p[1] for p in points) / 3.0
            view = (0.0, -1.0, 0.0)
        else:
            distance, up = eye
            tilt = math.atan2(up - 14.0, distance)      # look at the plant's lower half
            ct, st = math.cos(tilt), math.sin(tilt)
            cam = [(x, (y + distance) * ct - (z - up) * st, (y + distance) * st + (z - up) * ct)
                   for x, y, z in points]
            screen = [(x * distance / max(d, 1.0), h * distance / max(d, 1.0) + 14.0)
                      for x, d, h in cam]
            depth = sum(d for _, d, _ in cam) / 3.0
            view = (0.0, -ct, st)
        facing = sum(p * q for p, q in zip(n, view, strict=True))
        if facing < 0.0:
            if not two_sided:
                continue
            n = [-q for q in n]
        lit = 0.55 + 0.45 * max(sum(p * q for p, q in zip(n, _LIGHT, strict=True)), 0.0)
        lit *= 0.72 + 0.28 * min(max(shade, 0.0), 1.0)
        placed.append((depth, [(box[0] + centre_x + x * scale, box[1] + ground_y - z * scale)
                               for x, z in screen], tuple(int(q * lit) for q in rgb)))
    for _, polygon, color in sorted(placed, key=lambda item: -item[0]):
        draw.polygon(polygon, fill=color)


def contact_sheet(types, cell: int = 300):
    """One row per type: three side views, then the same three from a 5'-6" eye 8' away."""
    s = cell * _SS
    image = Image.new("RGB", (s * 2 * VARIANTS, s * len(types)), _BACKGROUND)
    draw = ImageDraw.Draw(image)
    for row, ptype in enumerate(types):
        reach = max(ptype.mature_height.inches, ptype.mature_spread.inches)
        scale = 0.78 * s / reach
        for k in range(VARIANTS):
            for view, eye in ((0, None), (1, (96.0, 66.0))):
                box = ((view * VARIANTS + k) * s, row * s)
                draw.rectangle((box[0], box[1] + 0.92 * s, box[0] + s, box[1] + s), fill=_GROUND)
                _draw(image, box, _faces(ptype, k), eye, scale * (0.9 if eye else 1.0),
                      s / 2.0, 0.92 * s)
    image = image.resize((image.width // _SS, image.height // _SS), Image.LANCZOS)
    draw = ImageDraw.Draw(image)
    for row, ptype in enumerate(types):
        counts = [build_prototype(ptype, k).triangle_count for k in range(VARIANTS)]
        budget = HABIT_TRIANGLE_BUDGET.get(ptype.habit, 420)
        draw.text((8, row * cell + 6), f"{ptype.tag}  {ptype.habit or ptype.form}  "
                  f"{ptype.mature_height.inches:.0f} x {ptype.mature_spread.inches:.0f} in  "
                  f"{counts} of {budget} triangles", fill=(20, 20, 20))
        for k in range(1, 2 * VARIANTS):
            draw.line((k * cell, row * cell, k * cell, (row + 1) * cell), fill=(210, 214, 216))
        print(f"{ptype.habit or ptype.form:24} {ptype.tag:18} triangles {counts} / {budget}")
    return image


def line_up(types, pixels_per_inch: float = 5.0):
    """Every type side by side at one scale, side on."""
    scale = pixels_per_inch * _SS
    gap = 8.0
    width = sum(t.mature_spread.inches + gap for t in types) + gap
    top = max(t.mature_height.inches for t in types) + 8.0
    image = Image.new("RGB", (int(width * scale), int((top + 9.0) * scale)), _BACKGROUND)
    ground = top * scale
    ImageDraw.Draw(image).rectangle((0, ground, image.width, image.height), fill=_GROUND)
    x, labels = gap, []
    for ptype in types:
        x += ptype.mature_spread.inches / 2.0
        _draw(image, (0, 0), _faces(ptype, 0), None, scale, x * scale, ground)
        labels.append((x, ptype.tag.removeprefix("PT-")))
        x += ptype.mature_spread.inches / 2.0 + gap
    image = image.resize((image.width // _SS, image.height // _SS), Image.LANCZOS)
    draw = ImageDraw.Draw(image)
    for n, (x, label) in enumerate(labels):
        draw.text((x * pixels_per_inch - 3 * len(label), (top + 1.0 + 3.5 * (n % 2))
                   * pixels_per_inch), label, fill=(20, 20, 20))
    return image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--habit", default="", help="comma-separated habits; default every one")
    parser.add_argument("--line-up", action="store_true", help="all at one true scale")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    wanted = [h for h in args.habit.split(",") if h]
    types = [t for t in PLANT_TYPES if (t.habit in wanted if wanted else True)]
    missing = set(wanted) - {t.habit for t in types} | set(wanted) - set(HABIT_BUILDERS)
    if missing:
        raise SystemExit(f"no builder or no catalog type for {sorted(missing)}")
    image = line_up(types) if args.line_up else contact_sheet(types)
    image.save(args.out)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
