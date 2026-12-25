"""What a derived detail is called in its caption: the joint in a builder's words, then every
wall it is drawn for ("Sill at foundation, north and south walls").
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from typing import TYPE_CHECKING

from shapely.geometry import LineString, Polygon

from typehaus.emit.draw.callouts import TYPICAL_KEYS
from typehaus.emit.draw.typography import and_list
from typehaus.model.enums import Occupancy

if TYPE_CHECKING:
    from typehaus.emit.draw.details import DerivedDetail
    from typehaus.resolve.model import ResolvedModel

#: The library's own transition titles, as a crew says them. A house's own title stands.
_SAID = {"wall on foundation": "Sill at foundation", "rim band": "Floor line",
         "stack shelf": "Step in the wall", "interior stack shelf": "Interior wall step",
         "framed opening": "{unit}", "foundation opening": "{unit} in foundation wall",
         "exterior door opening": "Exterior door", "unheated wall opening": "{place} {unit}",
         "unheated wall eave": "{place} eave"}
_BESIDE_M = 0.3     #: a room's own wall, from the room's edge
_COMPASS = ("north", "east", "south", "west")
_METALS = ("steel", "aluminum")


def detail_titles(model: ResolvedModel, details: Iterable[DerivedDetail]) -> dict:
    """``(key, part) -> title``, no two drawings alike: the joint, then only as much of the
    siding, the walls and the build-up as tells it from its neighbours."""
    from typehaus.emit.draw.view_titles import assembly_titles

    details = list(details)
    plain = assembly_titles(model, details)
    named = {(d.key, d.part): d.view.title for d in details if d.key in TYPICAL_KEYS}
    details = [d for d in details if d.key not in TYPICAL_KEYS]
    whole = [d for d in details if d.part is None and d.twin_of is None]
    heads = {d.key: _head(model, d, plain[(d.key, None)]) for d in whole}
    faces = _faces(model, details)
    outer = {d.key for d in whole if faces.get(d.key)}
    titles = _with_siding(model, whole, heads, outer)
    for d in whole:
        if d.key in outer and len(faces[d.key]) < len(_COMPASS):
            titles[d.key] += f", {_walls(faces[d.key])}"
    count, built = Counter(titles.values()), {}
    for d in whole:   # an inside wall is told apart by its build-up
        if count[titles[d.key]] > 1 or (d.key not in outer and titles[d.key] == heads[d.key]):
            said = plain[(d.key, None)].partition(": ")[2]
            if titles[d.key] != heads[d.key] and (siding := _siding(model, d)):
                said = said.replace(f" with {siding}", "")   # said, or the same on all
            built[d.key] = said
    longer = {}
    for key, said in built.items():
        alike = {o.partition(" with ")[0] for k, o in built.items() if titles[k] == titles[key]}
        own = said.partition(" with ")[2]
        if key in outer and len(alike) == 1 and own:
            said = own   # the walls they share tell nothing apart
        longer[key] = f"{titles[key]}: {said}" if said and said not in titles[key] else titles[key]
    titles |= longer
    _numbered(titles)
    titles |= {d.key: titles[d.twin_of] for d in details if d.twin_of in titles}
    return named | {(d.key, d.part): titles[d.key] + (f", enlarged {d.part}" if d.part else "")
            for d in details if d.key in titles}


def place(model: ResolvedModel, derived: DerivedDetail) -> str:
    """The part of the house an unheated wall belongs to: ``Dormer``, ``Garage`` or ""."""
    from typehaus.emit.draw.detail_components.geometry import condition_opening, condition_walls

    tags = set(derived.condition.element_tags)
    opening = condition_opening(model, derived.condition)
    walls = condition_walls(model, derived.condition) or []
    tags |= {w.tag for w in walls} | ({opening.wall_tag} if hasattr(opening, "wall_tag") else set())
    for dormer in model.plan.elements_of_kind("Dormer"):
        if tags & {dormer.roof, *dormer.front_wall, *dormer.cheek_walls}:
            return "Dormer"
    if any(room.occupancy == Occupancy.GARAGE.value and room.storey == wall.storey
           and len(room.axis_face) >= 3
           and Polygon(room.axis_face).distance(LineString(wall.axis)) < _BESIDE_M
           for wall in walls for room in model.rooms):
        return "Garage"
    return ""


def unit_word(model: ResolvedModel, derived: DerivedDetail) -> str:
    from typehaus.emit.draw.detail_components.geometry import condition_opening

    drawn = condition_opening(model, derived.condition)
    if drawn is None:
        return "opening"
    return "window" if drawn.kind == "window" else "door" if drawn.is_door else "opening"


def _head(model, derived, plain: str) -> str:
    from typehaus.emit.draw.detail_components.geometry import condition_walls
    from typehaus.emit.draw.view_titles import sentence, storey_name

    base = plain.partition(": ")[0]
    own = getattr(derived.transition, "title", None) or base
    said = _SAID.get(own.lower())
    if said is None:
        if derived.condition.kind.value == "roof_ridge":
            return plain
        return base
    if _roof_edge(model, derived.condition, derived.direction) == "rake":
        said = said.replace("eave", "rake")
    words = said.format(place=place(model, derived).lower(),
                        unit=unit_word(model, derived)).strip()
    if derived.condition.kind.value == "storey_stack":
        upper = max(condition_walls(model, derived.condition), key=lambda w: w.z0_m, default=None)
        if upper is not None:
            words += f" at {storey_name(upper.storey).lower()}"
    return sentence(words)


def _roof_edge(model, condition, across: str) -> str:
    """``eave`` or ``rake`` where a wall that runs square to ``across`` meets the roof."""
    roof = next((r for r in model.roofs if r.tag in condition.element_tags), None)
    if condition.kind.value != "wall_roof" or roof is None:
        return ""
    return "rake" if roof.ridge_direction == across and roof.form != "hip" else "eave"


def _faces(model, details) -> dict[str, set[str]]:
    """``drawn key -> compass names`` of every outside wall it stands for, twins included. A
    gable's end wall is not one of an eave's, whatever the two are built of."""
    from typehaus.emit.draw.detail_components.geometry import condition_walls
    from typehaus.emit.draw.elevation import FACE_NAMES
    from typehaus.emit.draw.view_titles import _layers
    from typehaus.resolve import compass
    from typehaus.resolve.detail_keys import detail_keys

    details = list(details)
    drawn = {d.key: d.twin_of or d.key for d in details}
    edge = {d.key: _roof_edge(model, d.condition, d.direction) for d in details}
    found: dict[str, set[str]] = {}
    for condition, key, _kind in detail_keys(model):
        walls = condition_walls(model, condition) if key in drawn else None
        wall = max(walls, key=lambda w: w.z0_m) if walls else None
        opening = condition.kind.value == "opening_perimeter"
        if wall is None or not (opening and wall.is_foundation or any(
                la.function.value == "cladding"
                for w in walls for la in _layers(model, w.assembly))):
            continue
        out = compass.wall_outward_normal(wall, model)
        if _roof_edge(model, condition, "y" if abs(out[1]) > abs(out[0]) else "x") != edge[key]:
            continue
        name = compass.facade_name(out, model.plan.project.site)
        found.setdefault(drawn[key], set()).add(FACE_NAMES[name])
    return found


def _walls(faces: set[str]) -> str:
    names = [n for n in _COMPASS if n in faces]
    return f"{and_list(names)} wall{'s' if len(names) > 1 else ''}"


def _with_siding(model, whole, heads: dict[str, str], outer: set[str]) -> dict[str, str]:
    """The siding, where one joint is drawn once for each kind."""
    out = dict(heads)
    for head in set(heads.values()):
        alike = [d for d in whole if heads[d.key] == head and d.key in outer]
        words = {d.key: short_siding(_siding(model, d)) for d in alike}
        if len(set(words.values())) > 1 and all(words.values()):
            out |= {key: f"{head}, {word}" for key, word in words.items()}
    return out


def _siding(model, derived) -> str:
    from typehaus.emit.draw.view_titles import _assemblies, _layers, _material_words

    return next((_material_words(model, la.material_ref) for ref in _assemblies(model, derived)
                 for la in reversed(_layers(model, ref)) if la.function.value == "cladding"), "")


def short_siding(siding: str) -> str:
    """``PBR exposed-fastener steel panel`` -> ``steel panel``; three words stand."""
    words = siding.split()
    if len(words) > 3:
        words = [next((w for w in words if w in _METALS), words[0]), words[-1]]
    return " ".join(words)


def _numbered(titles: dict[str, str]) -> None:
    count, seen = Counter(titles.values()), Counter()
    for key, title in list(titles.items()):
        if count[title] > 1:
            seen[title] += 1
            titles[key] = f"{title}, type {seen[title]}"
