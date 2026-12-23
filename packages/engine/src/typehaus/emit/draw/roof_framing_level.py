"""What S-102 frames: one roof, or roofs that meet, with what carries them and their marks.

Truss marks run through the whole house, one for each truss type and design snow, so S-001's
criteria and every roof plan name a truss alike. Nothing here draws.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field

from typehaus.emit.draw.framing_levels import (
    MarkItem,
    _beam_span_m,
    _is_bearing_role,
    _load_path_posts,
    _wall_headers,
    beam_post_items,
    header_items,
)
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.structural_common import TrussSnow, truss_snow
from typehaus.emit.draw.view_index import view_index
from typehaus.model.enums import LayerFunction
from typehaus.resolve.framing.roof_diaphragm import (
    DIAPHRAGM_BLOCK_CONNECTION,
    JOINT_NAILER_CONNECTION,
    PANEL_EDGE_BLOCK_CONNECTION,
)
from typehaus.resolve.framing.tables import DEFAULT_SPACING
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.roof_intersection import deck_walls, dormers
from typehaus.resolve.room_openings import exterior_side

RIDGE, TRUSS = "ridge_beam", "roof_truss"
#: The structural members a roof framing plan keys. Deck, cladding, furring, fascia and soffit
#: belong to the roof plan.
ROOF_MEMBER_CATEGORIES = (
    ("rafter", "R", "Rafter"),
    (RIDGE, "RB", "Ridge beam"),
    (TRUSS, "T", "Roof truss"),
    ("outlooker", "OL", "Gable outlooker"),
    ("barge_rafter", "BR", "Barge rafter"),
    ("stud", "GS", "Gable-end stud"),
    ("blocking", "BK", "Eave blocking"),
    ("ridge:board", "RD", "Ridge board"),
    ("valley-set:plate", "VP", "Valley plate"),
    ("dormer:ceiling-tie", "CJ", "Ceiling tie"),
)
RIDGE_BOARD, VALLEY_PLATE = "ridge:board", "valley-set:plate"
_KINDS = frozenset(kind for kind, _prefix, _title in ROOF_MEMBER_CATEGORIES)
_BLOCKING_TITLES = {
    DIAPHRAGM_BLOCK_CONNECTION: "Collector block",
    JOINT_NAILER_CONNECTION: "Joint nailer",
    PANEL_EDGE_BLOCK_CONNECTION: "Panel edge block",
}
AS_DRAWN = frozenset(_BLOCKING_TITLES.values())

MarkKey = tuple[str, str]  #: (roof tag, member child key)


@dataclass(frozen=True)
class RoofFrame:
    """The roofs of one plan and everything under them."""

    roofs: tuple[ResolvedRoof, ...]
    marks: dict  #: roof members by ``MarkKey``; beams, posts and headers by tag
    snow: dict[MarkKey, TrussSnow] = field(default_factory=dict)
    walls: tuple = ()       #: the walls under them; a dormer's own under a dormer
    bearing: frozenset = frozenset()  #: tags of the ones the roofs seat on
    beams: tuple = ()       #: (authored Beam, span_m)
    posts: tuple = ()
    headers: tuple = ()     #: (wall, member, opening tag)
    on_deck: tuple = ()     #: the walls of a dormer that stands on these roofs

    def members(self) -> list[tuple[str, str, object]]:
        """``(mark, roof tag, member)`` in schedule order."""
        return [(self.marks[roof.tag, m.child_key], roof.tag, m) for roof in self.roofs
                for m in drawn_members(roof)]


def member_kind(member) -> str:
    """The row of ``ROOF_MEMBER_CATEGORIES`` a member files under: by its joint where a plate or
    a joist is one of a roof's own, else by category."""
    return member.connection if member.connection in _KINDS else member.category


def drawn_members(roof: ResolvedRoof) -> list:
    return [m for m in roof.members if member_kind(m) in _KINDS]


def is_ridge_plate(member) -> bool:
    """A ridge member borne on walls its whole run spans nothing: a plate, not a beam."""
    return member.category == RIDGE and member.continuously_supported


def member_title(member) -> str:
    if is_ridge_plate(member):
        return "Ridge plate"
    if member.category == "blocking" and member.connection in _BLOCKING_TITLES:
        return _BLOCKING_TITLES[member.connection]
    if member.category == TRUSS:
        return "Gable truss" if "gable" in member.profile else "Truss"
    return next(title for category, _p, title in ROOF_MEMBER_CATEGORIES
                if category == member_kind(member))


def _ordered(model: ResolvedModel) -> list[ResolvedRoof]:
    levels = {s.tag: s.elevation.meters for s in model.plan.storeys}
    return sorted(model.roofs, key=lambda r: (levels.get(r.storey, 0.0), r.tag))


def roof_groups(model: ResolvedModel) -> list[tuple[str, ...]]:
    """The roofs of each S-102 plan: one roof, or roofs whose decks are nailed across a joint."""
    groups: list[tuple[str, ...]] = []
    joined = {}
    for roof in model.roofs:
        delivery = getattr(getattr(model.plan.by_tag(roof.tag), "diaphragm", None),
                           "delivers_to", None)
        if delivery is not None:
            joined[roof.tag] = delivery.roof
    for roof in _ordered(model):
        near = {roof.tag, joined.get(roof.tag), *(a for a, b in joined.items() if b == roof.tag)}
        at = next((i for i, group in enumerate(groups) if near & set(group)), None)
        if at is None:
            groups.append((roof.tag,))
        else:
            groups[at] += (roof.tag,)
    return groups


def roof_view_id(tags: Sequence[str]) -> str:
    return f"roof_framing.{'+'.join(tags)}"


def roof_sheet(model: ResolvedModel, tag: str) -> str:
    """Where the framing plan of roof ``tag`` prints, alone or with its neighbours."""
    index = view_index(model)
    for view_id in index.refs:
        family, _, tags = view_id.partition(".")
        if family == "roof_framing" and tag in tags.split("+"):
            return index.cite(view_id)
    return ""


def roof_marks(model: ResolvedModel, preferences: object = None) -> tuple[dict, dict]:
    """``(marks, snow)`` of every roof member in the house, by ``MarkKey``."""
    return memo(model, ("roof_marks", id(preferences)), lambda: _marks(model, preferences))


def _marks(model: ResolvedModel, preferences: object) -> tuple[dict, dict]:
    marks: dict[MarkKey, str] = {}
    snow: dict[MarkKey, TrussSnow] = {}
    roofs = _ordered(model)
    for roof in roofs:
        snow.update({(roof.tag, load.key): load for load in truss_snow(model, roof, preferences)})
    for category, prefix, _title in ROOF_MEMBER_CATEGORIES:
        known: dict[tuple, str] = {}
        for roof in roofs:
            members = [m for m in roof.members if member_kind(m) == category]
            if category == TRUSS:
                along = 0 if roof.ridge_direction == "x" else 1
                members.sort(key=lambda m: m.p0[along])
            for member in members:
                load = snow.get((roof.tag, member.child_key))
                alike = (member_title(member), member.profile,
                         member_spacing(model, roof, member)) + (
                    (getattr(roof_framing_spec(model, roof), "member", None),
                     round(member.length_m, 2), getattr(member.truss, "tail_lo_m", None),
                     getattr(member.truss, "tail_hi_m", None), *(
                        round(psf, 1) for psf in ((load.flat_psf, load.drift_psf, load.total_psf)
                                                  if load else ()))) if category == TRUSS else ())
                marks[roof.tag, member.child_key] = known.setdefault(
                    alike, f"{prefix}{len(known) + 1}")
    return marks, snow


@dataclass(frozen=True)
class CarriedBy:
    """What stands under a plan's roofs."""

    walls: tuple = ()       #: the walls under them; a dormer's own under a dormer
    bearing: frozenset = frozenset()  #: tags of the ones the roofs seat on
    beams: tuple = ()       #: (authored Beam, span_m)
    posts: tuple = ()
    headers: tuple = ()     #: (wall, member, opening tag)
    on_deck: tuple = ()     #: the walls of a dormer that stands on these roofs

    def items(self) -> Iterator[MarkItem]:
        yield from beam_post_items(self.beams, self.posts)
        yield from header_items(self.headers)


def roofs_named(model: ResolvedModel, tags: Sequence[str]) -> tuple[ResolvedRoof, ...]:
    return tuple(r for r in _ordered(model) if r.tag in tags)


def carried_by(model: ResolvedModel, roofs: Sequence[ResolvedRoof]) -> CarriedBy:
    refs = dict.fromkeys(ref for roof in roofs for ref in
                         getattr(model.plan.by_tag(roof.tag), "bearing_refs", None) or ())
    storeys = {roof.storey for roof in roofs}
    mine = [d for d in dormers(model.plan) if d.roof in {roof.tag for roof in roofs}]
    own = {tag for d in mine for tag in (*d.front_wall, *d.cheek_walls)}
    if len(mine) == len(roofs):
        walls = tuple(w for w in model.walls if w.tag in own)
    else:
        walls = tuple(w for w in model.walls if w.storey in storeys)
    stands = deck_walls(model.plan) - own
    on_deck = tuple(w for w in walls if w.tag in stands)
    walls = tuple(w for w in walls if w.tag not in stands)
    bearing = frozenset(w.tag for w in walls if w.tag in refs or _is_bearing_role(model, w))
    beams = tuple((beam, _beam_span_m(model, beam)) for tag in refs
                  if (beam := model.plan.by_tag(tag)) is not None and beam.element_kind == "Beam")
    headers = _wall_headers(model, tuple(w for w in walls if w.tag in bearing
                                         or exterior_side(model, w) is not None))
    return CarriedBy(walls, bearing, beams, _load_path_posts(model, beams), headers, on_deck)


def roof_frame(model: ResolvedModel, tags: Sequence[str],
               preferences: object = None) -> RoofFrame | None:
    """The framing of the roofs named, or ``None`` where the house has none of them."""
    from typehaus.emit.draw.framing_marks import framing_marks

    roofs = roofs_named(model, tags)
    if not roofs:
        return None
    marks, snow = roof_marks(model, preferences)
    under, house = carried_by(model, roofs), framing_marks(model)
    own = {key: house[key] for key, _prefix, _spec in under.items()}
    return RoofFrame(roofs, {**marks, **own}, snow, under.walls, under.bearing,
                     under.beams, under.posts, under.headers, under.on_deck)


def roof_framing_spec(model: ResolvedModel, roof: ResolvedRoof):
    """The authored member and spacing of the roof assembly's structure layer."""
    assembly = model.plan.library.resolve_assembly(roof.assembly)
    if assembly is None:
        return None
    return next((layer.framing for layer in assembly.layers
                 if layer.function is LayerFunction.STRUCTURE and layer.framing is not None),
                None)


def spacing_words(model: ResolvedModel, roof: ResolvedRoof) -> str:
    """The spacing the roof was framed at: the authored one, else the framing default."""
    spec = roof_framing_spec(model, roof)
    if spec is None:
        return "—"
    return f'{(spec.spacing or DEFAULT_SPACING).inches:.0f}" o.c.'


def member_spacing(model: ResolvedModel, roof: ResolvedRoof, member) -> str:
    """The spacing a roof member's schedule row prints."""
    if member_kind(member) in (RIDGE, "barge_rafter", RIDGE_BOARD, VALLEY_PLATE):
        return "—"
    return "As drawn" if member_title(member) in AS_DRAWN else spacing_words(model, roof)
