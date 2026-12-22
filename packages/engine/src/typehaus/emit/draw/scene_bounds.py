"""How much model space a scene covers, with and without its lettering."""

from __future__ import annotations

from typehaus.emit.draw.scene import Leader, Scene, Text
from typehaus.emit.draw.typography import CHAR_ASPECT

# Fallback model-space size (inches) for leader notes whose ``Leader.height`` is unset/zero.
_LEADER_TEXT_H = 1.6


def geometry_bounds(scene: Scene) -> tuple[float, float, float, float] | None:
    """Model-space bbox of the **drawing** — points and boundaries, nothing else.

    The rule the whole paper-space arrangement rests on: *text never enters the drawing's
    bbox*. A bbox that grows on lettering makes the drawing's scale a function of how much
    prose is attached to it, which is how a 40" junction cut ended up at 1/8" = 1'-0" on a
    card whose right half was notes. Annotation is placed **into** a frame the geometry
    chose; it does not get a vote on what that frame is.

    Paper-space nodes are skipped for the same reason — they are not in this coordinate
    system at all.
    """
    us: list[float] = []
    zs: list[float] = []
    for node in scene.nodes:
        if getattr(node, "space", "model") != "model":
            continue
        points = getattr(node, "points", None) or getattr(node, "boundary", None)
        if points:
            us.extend(p[0] for p in points)
            zs.extend(p[1] for p in points)
    if not us or not zs:
        return None
    return min(us), min(zs), max(us), max(zs)


def _scene_bounds(scene: Scene) -> tuple[float, float, float, float] | None:
    """Model-space bbox including the room lettering occupies — the **frameless** fit.

    With no paper decided, the figure is fitted to the content, and text placed by its
    anchor would be cropped off the edge unless the fit allows for its width. Wrong for a
    framed scene, which is why this survives beside :func:`geometry_bounds` rather than
    being repaired.
    """
    us: list[float] = []
    zs: list[float] = []
    for node in scene.nodes:
        points = getattr(node, "points", None) or getattr(node, "boundary", None)
        if points:
            us.extend(p[0] for p in points)
            zs.extend(p[1] for p in points)
        elif isinstance(node, (Text, Leader)):
            content = node.content if isinstance(node, Text) else node.text
            height = node.height or _LEADER_TEXT_H
            anchor = node.anchor if isinstance(node, Text) else node.at
            if not isinstance(anchor, tuple):
                continue
            width = max(len(line) for line in content.split("\n")) * height * CHAR_ASPECT
            lines = content.count("\n") + 1
            align = (_leader_align(node) if isinstance(node, Leader)
                     else getattr(node, "align", "left"))
            u0 = {"left": anchor[0], "center": anchor[0] - width / 2,
                  "right": anchor[0] - width}[align]
            us.extend((u0, u0 + width))
            zs.extend((anchor[1] - height * lines, anchor[1] + height * lines))
    if not us or not zs:
        return None
    return min(us), min(zs), max(us), max(zs)


def _leader_align(node: Leader) -> str:
    """Which way a leader's note text runs: away from the thing it points at.

    A note left of its target must grow leftward (right-aligned) or the lettering runs
    back across the leader line into the drawing — the layer-label ladder's strikethrough
    smear. ``at``/``to`` are plain points, so the side decides.
    """
    to = node.to if isinstance(node.to, tuple) else None
    if to is not None and node.at[0] < to[0]:
        return "right"
    return "left"
