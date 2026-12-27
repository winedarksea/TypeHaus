"""Framing dimension tables — one module, two consumers (solver + structural checks)."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

from typehaus.model.door_hardware import JambFraming
from typehaus.model.enums import DoorOperation
from typehaus.model.framing_standards import built_up_size
from typehaus.quantities import Length, ft, inch

# Nominal → actual dressed lumber dimensions (thickness, depth) in inches.
LUMBER_ACTUAL: dict[str, tuple[float, float]] = {
    "2x2": (1.5, 1.5),  # soffit ladder stock — profiles.cross_section reads this table too
    "2x3": (1.5, 2.5),
    "2x4": (1.5, 3.5),
    "2x6": (1.5, 5.5),
    "2x8": (1.5, 7.25),
    "2x10": (1.5, 9.25),
    "2x12": (1.5, 11.25),
    "1x4": (0.75, 3.5),
    "1x6": (0.75, 5.5),
    "4x6": (3.5, 5.5),  # dressed dimension lumber, also used edge-on as a knee brace
    "4x4": (3.5, 3.5),  # dressed post (stair-landing corner posts)
    "6x6": (5.5, 5.5),  # dressed post (e.g. balcony pillars)
    # NIST PS 20-10 Table 3: dimension at its dry size; a 7"+ timber face at its GREEN one
    # (1/2" off; 3/4" off dry), the way timbers are surfaced and sold.
    "3x3": (2.5, 2.5),
    "4x8": (3.5, 7.25),
    "6x8": (5.5, 7.5),
    "8x8": (7.5, 7.5),
}

#: The lengths dimensional lumber is ordered in, feet. A board joined over a support (a plate, a
#: girt) is bought in sticks up to the longest.
LUMBER_STOCK_FT = (8, 10, 12, 14, 16, 20)

DEFAULT_SPACING = inch(16)
DEFAULT_TEE_BLOCKING_SPACING = inch(24)


def member_actual(nominal: str) -> tuple[float, float]:
    return LUMBER_ACTUAL.get(nominal, (1.5, 5.5))


_RE_ROUND_SIZE = re.compile(r"^(\d+(?:\.\d+)?)\s+round$")
_RE_WXD_SIZE = re.compile(r"^(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)$")


def section_of(size: str | None) -> tuple[float, float, bool] | None:
    """A post or stick size as ``(width in, depth in, is round)``; None where it is neither
    ``"12 round"`` nor ``"6x6"``. A :data:`LUMBER_ACTUAL` size is nominal and reads dressed;
    any other ``WxD`` (``"5.5x5.5"``, a formed ``"16x16"``) states its true dimensions."""
    text = (size or "").strip().lower().split(":", 1)[0]
    if match := _RE_ROUND_SIZE.match(text):
        return float(match[1]), float(match[1]), True
    if match := _RE_WXD_SIZE.match(text):
        return *LUMBER_ACTUAL.get(text, (float(match[1]), float(match[2]))), False
    return None


def king_jack_counts(opening_width: Length) -> tuple[int, int]:
    """King + jack (trimmer) studs per side, from opening width: kings per R602.7.5; the
    jacks are the placeholder for a header no R602.7 row sized."""
    w_ft = opening_width.feet
    if w_ft <= 4.0:
        return (1, 1)
    if w_ft <= 6.0:
        return (1, 1)
    if w_ft <= 8.0:
        return (1, 2)
    return (2, 2)


def header_size(opening_width: Length, bearing: bool = True) -> str:
    """The span-only ladder: the placeholder for a header no R602.7 row sizes
    (``framing/header_choice.py``), and floor-opening headers."""
    w_ft = opening_width.feet
    if not bearing:
        return "2-2x6"
    if w_ft <= 4.0:
        return "2-2x8"
    if w_ft <= 6.0:
        return "2-2x10"
    if w_ft <= 8.0:
        return "2-2x12"
    return ENGINEERED_LVL  # beyond prescriptive; structural check flags it


ENGINEERED_LVL = "engineered-LVL"
# R602.7.4 permits a flat 2x4 nailer at a nonbearing opening.  It is an explicit authored
# option, not an inference from a short opening; the structural check validates the limits.
# ``flat 2xN nonbearing`` spells the same member at the wall's own depth: 2x4 is the code's
# minimum, and a flat 2x4 in a 2x6/2x8 wall leaves one face's finish with no head nailing.
FLAT_2X4_NONBEARING_HEADER = "flat 2x4 nonbearing"
_RE_FLAT_HEADER = re.compile(r"^\s*flat\s+(?P<member>2x(?:4|6|8|10|12))\s+nonbearing\s*$",
                             re.IGNORECASE)


def flat_header_member(spec: str | None) -> str | None:
    """The 2x an authored R602.7.4 flat nonbearing header lays flat, or ``None``."""
    match = _RE_FLAT_HEADER.match(spec or "")
    return match["member"].lower() if match else None

# Stocked LVL depths (inches). Beyond the prescriptive table ``header_size`` names an
# engineered member with no nominal lumber depth to look up, but the solver still has to
# place a member of a real depth — a 16 ft garage header drawn at the 2x depth of a
# bedroom door reads as a mistake in every section and takeoff.
LVL_STOCK_DEPTHS_IN = (9.25, 11.875, 14.0, 16.0, 18.0)
# Residential garage/gable header rule of thumb: depth ≈ span / 20, rounded up to stock.
LVL_DEPTH_SPAN_RATIO = 20.0

# Standard LVL billet thickness: one ply is 1.75" whatever its depth.
LVL_PLY_WIDTH_IN = 1.75

# An authored engineered-header spec (Door.header_spec / DoorType.header_spec), e.g.
# '2-ply 14" LVL' or '2-ply 11-7/8" LVL'. Depth is inches; the unit mark is optional.
_RE_HEADER_SPEC = re.compile(
    r'^\s*(?P<plies>\d+)\s*-\s*ply\s+(?P<depth>\d+(?:\.\d+)?)(?:-(?P<num>\d+)/(?P<den>[1-9]\d*))?\s*'
    r'(?:"|in\.?|inch(?:es)?)?\s+LVL\s*$',
    re.IGNORECASE,
)
# A one-piece billet, already spelled the way ``cross_section`` parses it: '5.25x7 LVL'.
_RE_HEADER_PIECE = re.compile(r'^\s*(?P<width>\d+(?:\.\d+)?)x(?P<depth>\d+(?:\.\d+)?)\s+LVL\s*$',
                              re.IGNORECASE)


def header_profile_from_spec(spec: str) -> str | None:
    """The canonical multi-ply LVL profile an authored header spec names, or ``None``.

    ``'2-ply 14" LVL'`` → ``"2-1.75x14 LVL"`` — a profile string
    :func:`typehaus.resolve.framing.profiles.cross_section` already parses (same shape as
    ``RIDGE_BEAM_DEFAULT``), so the member's plies, width and depth all read structurally.
    A spec this function cannot parse yields ``None`` and the caller falls back to the
    prescriptive table: a typo must never silently size a header.
    """
    flat = flat_header_member(spec)
    if flat is not None:
        return flat
    built_up = built_up_size(spec)
    if built_up is not None:
        return built_up  # '2-2x8': a sawn header on edge, the spelling the ladder emits
    piece = _RE_HEADER_PIECE.match(spec)
    if piece is not None:
        return f"{float(piece['width']):g}x{float(piece['depth']):g} LVL"
    match = _RE_HEADER_SPEC.match(spec)
    if match is None:
        return None
    depth = float(match["depth"]) + (int(match["num"]) / int(match["den"]) if match["num"] else 0)
    return f"{int(match['plies'])}-{LVL_PLY_WIDTH_IN:g}x{depth:g} LVL"


def header_depth(size: str, opening_width: Length) -> Length:
    """Actual depth of the header ``size`` names, so the solver never hardcodes one."""
    if size == ENGINEERED_LVL:
        required_in = opening_width.inches / LVL_DEPTH_SPAN_RATIO
        # Above the deepest stocked ply the member is a designed beam; the structural
        # check already flags every engineered header, so carry the deepest stock depth
        # rather than inventing a size.
        return inch(next((depth for depth in LVL_STOCK_DEPTHS_IN if depth >= required_in),
                         LVL_STOCK_DEPTHS_IN[-1]))
    # "2-2x12" → two plies of a 2x12; the depth is the ply depth, not the ply count.
    return inch(member_actual(size.split("-")[-1])[1])


@dataclass(frozen=True)
class OpeningFramingPattern:
    """How one door operation is framed beyond the shared king/jack/header pack.

    Only operations that genuinely differ get an entry; everything else is framed as a
    plain rough opening, which is what a swing or a surface-running slide actually needs.
    A pocket door does *not*: it parks its leaf inside the wall, so the framed extent is
    roughly twice the clear opening and the studs over the pocket are split. That is what
    ``pocket_cavity`` turns on.
    """

    #: Trimmer span carried per jack stud, or ``None`` to use ``king_jack_counts``.
    span_per_jack: Length | None = None
    #: Continuous jamb legs beside the trimmers, carrying the vertical door track.
    needs_track_jamb_legs: bool = False
    #: Horizontal backing over the head that the ceiling track and operator hang from.
    needs_track_backing: bool = False
    #: False → a flat nailer head instead of a bearing header (non-structural opening).
    header_is_structural: bool = True
    #: True → the opening carries a leaf-width pocket beside it: split studs instead of
    #: full-depth ones over the pocket run, a solid end post closing it, and a header that
    #: spans the rough opening *and* the pocket.
    pocket_cavity: bool = False


# An overhead sectional concentrates its whole reaction on two jamb packs and additionally
# carries the door's own weight, the counterbalance spring anchor and the operator track,
# so the width-only prescriptive table (capped at 2 kings + 2 jacks past 8 ft) under-frames
# it: a 16 ft span gets the same pack as a 9 ft one. Sizing the trimmer pack from the span
# and adding the track backing is the difference between a drawn door and a buildable one.
# One trimmer per 6 ft of span keeps the header's perpendicular-to-grain bearing on the
# jamb pack inside SPF allowables (a 16 ft door → three trimmers a side).
OVERHEAD_SPAN_PER_JACK = ft(6)
# The vertical track jambs and the head backing are 2x6 regardless of the wall's stud
# size — the track brackets and the operator hangers need that face width to land on.
OVERHEAD_TRACK_MEMBER = "2x6"

# A pocket door's leaf parks inside the wall, so the framed opening is the clear opening
# plus a pocket of the same width again. Every published frame kit sizes the rough opening
# at 2W + 1" (Johnson 1500PF, Cavity Sliders, Hartford all agree), which is exactly
# ``width + pocket_run(width)``.
POCKET_RUN_ALLOWANCE = inch(1)
# Split studs run at 12" o.c. rather than the wall's 16" module: each half is a fraction of
# a stud's depth, so the pocket's two skins need the closer spacing to stay flat under
# drywall. They are what the leaf runs between, and nothing may be fastened through them
# deeper than the skin — see ``POCKET_MAX_FASTENER``.
POCKET_SPLIT_STUD_SPACING = inch(12)
# A split stud is a pair of half-thickness legs with the leaf slot between them, so it is
# authored as a built-up ``2-1x4``: two 3/4"x3-1/2" halves, the same 3-1/2" depth as the
# 2x4 wall it stands in. Every kit ships its own split studs (steel), so the members carry
# ``supplied_by`` and the lumber takeoff skips them; they stay for geometry and clearances.
POCKET_SPLIT_STUD_MEMBER = "2-1x4"
POCKET_SPLIT_STUD_MEMBER_2X6 = "2-1x6"
POCKET_SPLIT_STUD_2X6_MIN_DEPTH = inch(5.5)
# The pocket's closed end is solid: ``frame_opening`` relocates that side's whole jamb pack
# there, so the king and jack together are the post the leaf stops against. It is the only
# solid framing along the run, and the only place a fixing may land in the wall's depth.
# Longest fastener that may enter either face over the pocket run. Every kit publishes this
# limit; past it the screw reaches the leaf. Carried here so the note, the check and the
# library record all cite one number.
POCKET_MAX_FASTENER = inch(1)


def pocket_run(clear_width: Length, rough_opening: Length | None = None) -> Length:
    """How far the pocket runs past the rough opening for a leaf of ``clear_width``.

    The leaf has to disappear completely, plus the split jamb it passes through, which is
    the 1" every frame-kit rough-opening table folds into its 2W + 1 formula. A kit that
    publishes its own RO (Eclisse: 2W + 2-1/2" at 36") passes it, and the run is the rest.
    """
    if rough_opening is not None:
        return inch(rough_opening.inches - clear_width.inches)
    return inch(clear_width.inches + POCKET_RUN_ALLOWANCE.inches)


def pocket_wall_is_deep(layers) -> bool:
    """Whether a pocket in a wall of ``layers`` takes the 2x6 split studs and kit."""
    structure = next((layer for layer in layers or () if layer.function == "structure"), None)
    return bool(structure and structure.thickness_m >= POCKET_SPLIT_STUD_2X6_MIN_DEPTH.meters)


def pocket_kit_takes_track_nailer(family: str | None, width_in: int, layers,
                                  plan=None) -> bool:
    """Whether the pocket kit this door is bought with screws its track into a wood nailer.

    A width no catalogued kit serves raises in the takeoff; here it keeps the generic nailer.
    """
    from typehaus.hardware.catalog import pocket_frame_kit

    try:
        kit = pocket_frame_kit(family, width_in, pocket_wall_is_deep(layers), plan)
    except LookupError:
        return True
    return kit.pocket_track_nailer


# A bifold hangs entirely from its own head track inside a non-bearing partition: it needs
# a flat head nailer to screw the track to, not a bearing header and trimmer pack. A pocket
# hangs from a head track the same way — the kit ships its own — so its head is a nailer
# too, and it additionally opens the cavity the leaf lives in.
OPENING_FRAMING_PATTERNS: dict[DoorOperation, OpeningFramingPattern] = {
    DoorOperation.OVERHEAD: OpeningFramingPattern(
        span_per_jack=OVERHEAD_SPAN_PER_JACK,
        needs_track_jamb_legs=True,
        needs_track_backing=True,
    ),
    DoorOperation.BIFOLD: OpeningFramingPattern(header_is_structural=False),
    DoorOperation.POCKET: OpeningFramingPattern(
        needs_track_backing=True,
        header_is_structural=False,
        pocket_cavity=True,
    ),
}


def opening_framing_pattern(operation: DoorOperation | None) -> OpeningFramingPattern:
    """The framing pattern for a door operation (``None`` → window/rough opening)."""
    if operation is None:
        return _DEFAULT_OPENING_PATTERN
    return OPENING_FRAMING_PATTERNS.get(operation, _DEFAULT_OPENING_PATTERN)


_DEFAULT_OPENING_PATTERN = OpeningFramingPattern()


def jamb_pack_counts(opening_width: Length,
                     pattern: OpeningFramingPattern,
                     jamb_framing: JambFraming | None = None,
                     table_jacks: int | None = None) -> tuple[int, int]:
    """King + jack studs per side for an opening framed under ``pattern``.

    An authored ``JambFraming`` wins, then the R602.7 row's NJ (``table_jacks``; the kings
    stay R602.7.5's). Patterns without a ``span_per_jack`` fall back to the width table;
    those with one size the trimmer pack from the actual span and match kings to jacks,
    since a jack that is not backed by a king has nothing to transfer its load into.
    """
    if jamb_framing is not None:
        return jamb_framing.kings, jamb_framing.jacks
    if table_jacks is not None:
        return king_jack_counts(opening_width)[0], table_jacks
    if pattern.span_per_jack is None:
        return king_jack_counts(opening_width)
    jacks = max(1, math.ceil(opening_width.meters / pattern.span_per_jack.meters))
    return (jacks, jacks)
