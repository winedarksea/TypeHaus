"""Simpson's HU, HUC and HUCQ heavy face-mount hangers, into wood and into a pour.

Split from ``simpson_hangers.py`` for the 500-line rule; same idiom and roles.
"""

from __future__ import annotations

from typehaus.hardware.catalog import (
    ROLE_CONCRETE_FACE_MOUNT_HANGER,
    ROLE_FACE_MOUNT_JOIST_HANGER,
    AllowableLoads,
    StructuralHardware,
)
from typehaus.library.hardware._common import _SIMPSON

#: The Simpson C-C masonry/concrete hanger table, read once and cited by all three records
#: below. Page 280 is the only page in the catalog that publishes a hanger load INTO a pour,
#: and everything about which family may be used there comes from it.
_C_C_MASONRY_HANGERS = (
    "Simpson Strong-Tie Wood Construction Connectors catalog C-C-2017, p. 280 "
    "\"HU/HUC/HSUR/L Hangers (cont.)\" — the masonry/concrete table, updated 04/17/17, "
    "read 2026-09-12. Footnote 1: uplift is already increased for wind/earthquake with no "
    "further increase allowed. Footnote 2: minimum f'c = 2,500 psi, minimum f'm = 1,500 psi. "
    "**Footnote 5: \"Products shall be installed such that Titen screws are not exposed to "
    "weather.\"** The table is headed \"Allowable Loads (DF/SP)\" and publishes NO SPF/HF "
    "column for the concrete case"
)

HUC_CONCRETE_HANGER = StructuralHardware(
    tag="simpson-huc-concealed-flange-hanger",
    name="HUC concealed-flange masonry/concrete hanger",
    role=ROLE_CONCRETE_FACE_MOUNT_HANGER,
    manufacturer=_SIMPSON,
    model="HUC",
    source="Simpson Strong-Tie HUC heavy concealed-flange face-mount hanger family "
           "(strongtie.com/huc) — a wood member hung on concrete or grout-filled masonry, "
           "the round header holes taking 1/4\" Titen concrete screws in place of the "
           "16d commons the wood-header table is measured through. **The FAMILY record, "
           "which is all a derived row can honestly name**: ``takeoff/hangers.py`` knows "
           "only \"this resolver-emitted hanger lands on a foundation wall\" and has no "
           "member depth to pick a model from. A house that knows the member authors the "
           "size (\"HUC212-3\"), and ``hardware_by_model`` prefers the exact record. "
           "This took the role from HUCQ on 2026-09-12: see that record for why",
)

#: **Retired from the concrete role, and kept as a capacity record — the retirement IS the
#: finding.** HUCQ was on ``ROLE_CONCRETE_FACE_MOUNT_HANGER`` for two reasons that both
#: turned out to be wrong, and a later reader reaching for it again should meet them rather
#: than a blank.
#:
#: 1. **HUCQ is not in the masonry/concrete table at all.** ``_C_C_MASONRY_HANGERS`` (p. 280)
#:    lists HU and HUC models only. The concrete capacity on that page comes from substituting
#:    the wood table's FACE NAILS with 1/4" Titen screws — and an HUCQ has no nail holes to
#:    substitute: the catalog's own HUCQ rows are fastened "(12) 1/4" x 2-1/2" SDS" to the
#:    header, a Strong-Drive wood screw that ships with the hanger and bites nothing in a pour.
#:    The product page says as much in one line: "for installation to masonry or concrete,
#:    see p. 279".
#: 2. **The seat was a size too narrow.** The four sunken-garden pockets carry a 3-ply 2x12
#:    at 4-1/2" x 11-1/4". HUCQ410-SDS is W 3-9/16" — a 4x seat, and 4x is 3-1/2" — so the
#:    beam was 15/16" wider than the hanger it was billed into. Nothing validates a
#:    ``Connector.size`` against the member it carries, so the model was silent for three
#:    weeks. ``houses/catlin/prices.toml`` half-noticed it and argued the wrong way round
#:    ("still inside the 4x width the -410 designates").
HUCQ_CONCRETE_HANGER = StructuralHardware(
    tag="simpson-hucq-concealed-flange-hanger",
    name="HUCQ concealed-flange hanger (WOOD HEADERS ONLY)",
    role=ROLE_CONCRETE_FACE_MOUNT_HANGER,
    manufacturer=_SIMPSON,
    model="HUCQ",
    source="Simpson Strong-Tie HUCQ concealed-flange hanger (strongtie.com/hucq) — a "
           "heavy concealed-flange hanger installed with Strong-Drive SDS screws supplied "
           "with the hanger. **It is a WOOD-header part.** " + _C_C_MASONRY_HANGERS
           + " lists HU/HUC only; HUCQ appears nowhere on it, and it carries no nail holes "
           "for the Titen substitution that page's loads are built on",
)

#: The triple-2x12 concealed-flange hanger the sunken garden's four beam pockets take.
#:
#: **HUC rather than HU**: both beam ends land in a 6" pocket cast in a 12" wall, so an
#: exposed face flange has nowhere to go — the same reasoning that rejected LUS210 here.
#: **-212-3 rather than -410**: the member is a 3-ply 2x12, 4-1/2" x 11-1/4", and the seat
#: has to be the member's.
#: **The WOOD twin of the record below, added 2026-09-14.** The two share one row of
#: C-C-2017 p. 136 — "HU212-3 / HUC212-3" — and the same 14 ga, W 4-11/16", H 10-5/16"
#: seat for three plies of 2x12. What separates them is the SUBSTRATE, and it is the whole
#: reason both exist: the HUC is a CONCRETE face-mount part (ROLE_CONCRETE_FACE_MOUNT_HANGER,
#: Titen screws into a pour, p. 280) and the HU is nailed into wood.
#:
#: Catlin needs both because its four porch-beam ends now land two different ways. The two
#: OUTER ends sit in 6" pockets in the 12" cast side walls and take the HUC (CN-SG-HGR-W/E).
#: The four INNER ends stop at PT-SG-BF2 / PT-SG-BR2's east and west faces and hang off a
#: 5 1/2" wood post (CN-SG-HGR-C*2-*), which is this part. **The HUC's one advantage over
#: the HU is a concealed flange, and a 5 1/2" post cannot host one** — there is nothing for
#: it to disappear into — so specifying the HUC at the pillar would buy a concrete-only load
#: table and an uninstallable flange at the same time.
#:
#: The plain model string is deliberate: ``hardware_by_model`` is exact-match, and a stray
#: "Z" would silently yield no allowable at all.
#:
#: **The SPF/HF load columns of that row are NOT transcribed here, and that is recorded
#: rather than guessed.** p. 136 was read for the seat dimensions (2026-09-12); its uplift
#: and download columns have not been. Nothing in the engine grades a ``Connector.size``
#: against an allowable, so this omission costs no check — but it is a real gap for anyone
#: sizing this joint, and the APVKB precedent in this file is that an unread or absent row
#: says so in the citation instead of carrying a number nobody sourced.
#: The north entry's two seat beams hang off the 6x6 KDAT canopy columns on these. Owner's
#: call 2026-09-15: **HU28-2Z, not HUC** — an HUC is the concealed-flange twin for screwing
#: into a POUR, and these land on wood. ZMAX (G185) rather than stainless is accepted
#: because the joint is already effectively bearing on the column below it, so a coating
#: failure here is not catastrophic; it is the same reasoning the ABU66SS did NOT get.
#:
#: ** THE ALLOWABLE IS DELIBERATELY UNREAD, WHICH IS A STATEMENT AND NOT AN OMISSION. **
#: ``allowable=None`` is this schema's "nobody has looked yet", distinct from an
#: ``AllowableLoads`` whose values are all ``None`` ("somebody looked, the report published
#: nothing"). The C-C SPF/HF face-mount row for this model has not been read, and
#: transcribing a DF/SP figure in its place is the one error this file's own rule 3 calls
#: out as "an unconservative error that no amount of care downstream can detect" — SPF runs
#: materially below DF/SP on every hanger row. Read p. 136's HU28 row before this joint is
#: sized or installed.
#:
#: It lives in ``CAPACITY_ONLY_RECORDS``, not ``STRUCTURAL_HARDWARE``: the latter would make
#: ``hardware_for_role`` ambiguous for ROLE_FACE_MOUNT_JOIST_HANGER and raise a LookupError,
#: killing every derived hanger row in the house. What it is here FOR is identity — without
#: a record, ``hardware_by_model``'s prefix matching captions the BOM line with whatever
#: family sorts first under "HU".
HU28_2Z_FACE_MOUNT_HANGER = StructuralHardware(
    tag="simpson-hu28-2z-face-mount-hanger",
    name="HU28-2Z face-mount hanger, double 2x8 (ZMAX)",
    role=ROLE_FACE_MOUNT_JOIST_HANGER,
    manufacturer=_SIMPSON,
    model="HU28-2Z",
    fits_nominal=("2-2x8",),
    source="Simpson Strong-Tie HU28-2 in ZMAX (G185) — the WOOD face-mount hanger, nailed "
           "into the 6x6 KDAT column rather than screwed into a pour. Chosen over the HUC "
           "twin by the owner on 2026-09-15 because the carrying member here is wood. "
           "14 ga, W 3-1/8\", H 6-5/16\", B 2-1/2\" (strongtie.com HU page, read 2026-10-31; "
           "the drawn body, resolve/connector_geometry/hangers.py). ALLOWABLES NOT YET "
           "TRANSCRIBED: read the C-C SPF/HF face-mount table's HU28-2 row before sizing or "
           "installing this joint",
)


HU212_3_FACE_MOUNT_HANGER = StructuralHardware(
    tag="simpson-hu212-3-face-mount-hanger",
    name="HU212-3 face-mount hanger, triple 2x12",
    role=ROLE_FACE_MOUNT_JOIST_HANGER,
    manufacturer=_SIMPSON,
    model="HU212-3",
    source="Simpson Strong-Tie HU212-3 — 14 ga, W 4-11/16\", H 10-5/16\", B 2-1/2\" "
           "(C-C-2017 p. 136, the SPF/HF face-mount table, HU212-3 / HUC212-3 row, read "
           "2026-09-12 for the dimensions). W 4-11/16\" takes the 4-1/2\" three-ply seat "
           "with 3/16\" to spare; H 10-5/16\" is the hanger's own height and is not the "
           "member depth. The WOOD twin of HUC212_3_CONCRETE_HANGER: same seat, nailed into "
           "a post instead of screwed into a pour",
    allowable=AllowableLoads(
        fasteners="NOT TRANSCRIBED. The HU family is nailed — the HUC twin's own concrete "
                  "schedule still puts (10) 10d common into the carried member, and on the "
                  "HU the header leg is nailed too rather than screwed into a pour — but "
                  "p. 136's counts for this model have not been read off the page. The "
                  "hanger ships with no fasteners, so a schedule has to come off that table "
                  "before this joint is installed, let alone sized",
        citation="C-C-2017 p. 136, HU212-3 / HUC212-3 row. **The SPF/HF uplift and download "
                 "columns of that row have not been read**; only the seat dimensions have. "
                 "The concrete numbers on the HUC212_3_CONCRETE_HANGER record below are "
                 "p. 280's and are NOT this part's — they are measured through Titen screws "
                 "into a pour. A load for this joint has to come off p. 136 itself",
    ),
)

HUC212_3_CONCRETE_HANGER = StructuralHardware(
    tag="simpson-huc212-3-concealed-flange-hanger",
    name="HUC212-3 concealed-flange hanger, triple 2x12",
    role=ROLE_CONCRETE_FACE_MOUNT_HANGER,
    manufacturer=_SIMPSON,
    model="HUC212-3",
    source="Simpson Strong-Tie HUC212-3 — 14 ga, W 4-11/16\", H 10-5/16\", B 2-1/2\" "
           "(C-C-2017 p. 136, the SPF/HF face-mount table, HU212-3 / HUC212-3 row, read "
           "2026-09-12). W 4-11/16\" takes the 4-1/2\" three-ply seat with 3/16\" to "
           "spare; H 10-5/16\" is the hanger's own height and is not the member depth. "
           "A SEPARATE record from the HUC family above and not a size within it, for the "
           "reason the H2.5ASS is separate: \"HUC212-3\".startswith(\"HUC\") is true, so "
           "without this row a BOM line reading HUC212-3 would be captioned with the "
           "family's name and carry no allowable at all",
    # p. 280, HUC212-3 (Max.) row, CONCRETE columns. The (Min.) row of the same model is
    # (16) screws for 1,135 lbf uplift / 4,920 lbf download; the Max. schedule is recorded
    # because it is what these four pockets are detailed to and the schedule is stated with
    # the number.
    #
    # ** THE DOWNLOAD IS NOT WHAT CARRIES THIS BEAM, AND THE RECORD SHOULD NOT BE READ AS
    # IF IT WERE. ** Each pocket is 6" deep and the beam is 4-1/2" wide, so 27 sq in of the
    # three-ply bears DIRECTLY on the cast sill of the pocket. The hanger's work here is
    # uplift and lateral restraint. See houses/catlin/notes/balcony_differential_movement.md.
    #
    # ** FOOTNOTE 5 IS A LIVE CONDITION, NOT BOILERPLATE. ** "Titen screws are not exposed to
    # weather" — and a pocket in the wall of an open garden is weather unless it is detailed
    # not to be. The condition is carried on the joint, not waved: the pocket is flashed, back-
    # sloped and sealed so the screws sit dry (notes/beam_water_protection.md). Type 316 Titen
    # Turbo exists, but these published loads are measured through the CARBON screw and
    # Simpson's stainless-parity letter (_L_F_SSNAILS) covers connector NAILS, not Titen
    # anchors — so a stainless substitution here would be an unpublished swap, not a free one.
    allowable=AllowableLoads(
        uplift_lb=1800.0,
        download_lb=5085.0,
        load_duration_factor=1.6,  # uplift only; footnote 1. The download is 100/125.
        species="DF/SP — **the masonry/concrete table publishes no SPF/HF column.** The "
                "member here is a 3-ply KDAT 2x12 (southern pine, SG 0.55), which is inside "
                "the column as published; the porch's SPF framing is not, and a later reader "
                "hanging an SPF member in a pour has no number on this page to use",
        fasteners="(22) 1/4\" x 2-3/4\" Titen 2 (TTN2-25234H) into the concrete and (10) "
                  "10d common into the joist — the (Max.) schedule. Titen TTN25234H may "
                  "also be used at full table loads. The (Min.) schedule is (16) screws and "
                  "(6) 10d for 1,135 lbf uplift / 4,920 lbf download",
        citation=_C_C_MASONRY_HANGERS + ". HUC212-3 (Max.) row, Concrete columns: uplift "
                 "1,800 lbf at 160%, download 5,085 lbf at 100/125%",
    ),
)
