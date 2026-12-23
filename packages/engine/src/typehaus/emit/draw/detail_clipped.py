"""Lettering a view's own frame cuts off, read off the drawn text and not off a guess."""

from __future__ import annotations

import logging

from typehaus.emit.draw.print_report import report

_LOG = logging.getLogger(__name__)
_OVER_IN = 0.03     #: a letter's own side bearing is not a cut


def report_clipped(fig, scene) -> None:
    """Report each piece of lettering the axes drawn last, a view's window, cuts into.
    What lies wholly outside was never part of the view."""
    import matplotlib
    from matplotlib.backends.backend_agg import RendererAgg

    # The PDF sets type unhinted; on screen, hinting makes a long line of small type 5% longer.
    with matplotlib.rc_context({"text.hinting": "none"}):
        _report(fig, scene, RendererAgg(1, 1, fig.dpi))


def _report(fig, scene, renderer) -> None:
    ax = fig.axes[-1]
    said = {" ".join((d.text or "").split()) for d in scene.annotation_diagnostics}
    x0, y0, x1, y1 = (v / fig.dpi for v in ax.get_window_extent(renderer).extents)
    for artist in ax.texts:
        words = " ".join(artist.get_text().split())
        if not words or words in said or not artist.get_clip_on():
            continue
        # The lettering alone: an annotation's own extent takes in its arrow.
        a, b, c, d = (v / fig.dpi for v in _text_box(artist, renderer))
        outside = a >= x1 or c <= x0 or b >= y1 or d <= y0
        over = max(x0 - a, y0 - b, c - x1, d - y1)
        if not outside and over > _OVER_IN:
            report(_LOG, "lost", words, "cut off at the drawing's edge",
                   "%s: lettering cut off at the drawing's edge", words, crop=(a, b, c, d))


def _text_box(artist, renderer) -> tuple[float, float, float, float]:
    from matplotlib.text import Annotation, Text

    if isinstance(artist, Annotation):
        artist.update_positions(renderer)
    return tuple(Text.get_window_extent(artist, renderer).extents)
