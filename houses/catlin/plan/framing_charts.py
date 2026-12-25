"""Which of the house's floor openings carries a published hole chart (decision #117).

The charts are the library's (``typehaus/library/joists.py``). Not editable. Hand-worked
against the house's runs in ``notes/framing_bore_limits.md`` §11.
"""

from typehaus import OpeningData
from typehaus.library.joists import VERSA_LAM_HEADER_HOLES

# The 2-ply 1 3/4" x 11 7/8" LVL header FO-S-ERV-CHASE carries (decision #118).
# Attached since 2026-11-08, when the BATH1 tub drain moved east of the
# header (notes/framing_bore_limits.md §12): nothing bores it now.
OPENING_DATA = (OpeningData(opening_ref="FO-S-ERV-CHASE", published_hole=VERSA_LAM_HEADER_HOLES),)
