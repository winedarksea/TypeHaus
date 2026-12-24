"""Which of the house's floor openings carries a published hole chart (decision #117).

The charts are the library's (``typehaus/library/joists.py``). Not editable. Hand-worked
against the house's runs in ``notes/framing_bore_limits.md`` §11.
"""

from typehaus.library.joists import VERSA_LAM_HEADER_HOLES

# The 2-ply 1 3/4" x 11 7/8" LVL header FO-S-ERV-CHASE carries (decision #118).
# Attached by `with_header_holes` since 2026-11-08, when the BATH1 tub drain moved east of the
# header (notes/framing_bore_limits.md §12): nothing bores it now.
_HEADER_HOLES = {"FO-S-ERV-CHASE": VERSA_LAM_HEADER_HOLES}


def with_header_holes(elements):
    """The storey's elements with each charted opening's `published_hole` set. The editable
    storey file cannot import this module, so the manifest attaches it."""
    return [e.model_copy(update={"published_hole": _HEADER_HOLES[e.tag]})
            if getattr(e, "tag", None) in _HEADER_HOLES else e for e in elements]
