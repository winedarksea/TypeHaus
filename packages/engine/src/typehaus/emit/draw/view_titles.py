"""What each view of the set is called, in words a plan checker reads.

A tag names an element to this engine; it is not a drawing's name. Storeys, roofs, stairs and
rooms are named off their own words, and a derived detail by its condition and the walls it
cuts ("Rim band: 2x6 wall with PBR panel over 10" concrete wall").
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable, Mapping
from typing import TYPE_CHECKING

from typehaus.emit.draw._shared import masonry_word
from typehaus.emit.draw.plan_labels import room_display_name
from typehaus.model.assembly import PartitionLayout
from typehaus.resolve.assembly_material import mineral_body

if TYPE_CHECKING:
    from typehaus.emit.draw.details import DerivedDetail
    from typehaus.resolve.model import ResolvedModel

#: Storey names that already say what the place is and take no "floor".
_PLACES = ("basement", "attic", "garage", "crawl", "roof", "deck", "loft", "foundation",
           "floor", "level", "entry", "court", "yard")

_SIDES = {"N": "north", "E": "east", "S": "south", "W": "west"}

#: Actual dressed depth, inches, to the name a framer uses.
_NOMINAL = {1.5: "2x2", 2.5: "2x3", 3.5: "2x4", 5.5: "2x6", 7.25: "2x8", 9.25: "2x10",
            11.25: "2x12"}
_POURED = ("concrete", "cmu", "block", "masonry")
_UNIT_WALLS = (("cmu", "block"), ("block", "block"), ("masonry", "masonry"))
_MAX_MATERIAL_CHARS = 36
_COATING_IN = 0.02

_KIND_TITLES = {"wall_foundation": "Wall on foundation", "wall_slab": "Wall at slab",
                "storey_stack": "Floor line", "stack_width_change": "Wall thickness change",
                "assembly_change": "Wall change", "opening_perimeter": "Opening",
                "wall_roof": "Wall at roof", "roof_ridge": "Ridge"}
#: Added when one transition's pattern spans several condition kinds.
_KIND_WORDS = {"wall_foundation": "at foundation", "wall_slab": "at slab",
               "storey_stack": "at floor line", "stack_width_change": "at shelf",
               "assembly_change": "at jog", "opening_perimeter": "at opening",
               "wall_roof": "at roof", "roof_ridge": "at ridge"}
_TAG = re.compile(r"\b[A-Z]{1,3}(-[A-Z0-9]+)+\b|\b[A-Z0-9]+(_[A-Z0-9]+)+\b")


def sentence(text: str) -> str:
    return text[:1].upper() + text[1:]


def tag_words(tag: str) -> str:
    """``RF-BW-CANOPY`` -> ``canopy``: the type prefix and short codes are not words."""
    parts = re.split(r"[-_ ]+", tag)
    kept = [p for p in parts[1:] if len(p) > 2 or p.isdigit()] or parts[1:] or parts
    return " ".join(kept).lower()


def storey_name(tag: str) -> str:
    """``main`` -> ``Main floor``; ``basement`` -> ``Basement``."""
    parts = re.split(r"[-_ ]+", tag.lower())
    words = " ".join([p for p in parts if len(p) > 1] or parts)
    return sentence(words if any(p in words for p in _PLACES) else f"{words} floor")


def storey_view(tag: str, what: str) -> str:
    return f"{storey_name(tag)} {what}"


def part_view(tag: str, part: str) -> str:
    """The far side of a storey's match line: a garage by name, else by where it is."""
    if part == "GARAGE":
        return "Garage plan"
    return f"{storey_view(tag, 'plan')}, {part.lower()}"


def roof_name(model: ResolvedModel, tag: str) -> str:
    dormers = {d.roof for d in model.plan.elements_of_kind("Dormer")}
    if tag in dormers and len(dormers) == 1:
        return "Dormer roof"
    words = tag_words(tag)
    names = Counter(tag_words(roof.tag) for roof in model.roofs)
    if names[words] > 1:  # two roofs reading alike keep their codes apart
        words = " ".join(re.split(r"[-_]+", tag)[1:]).lower()
    if not re.search(r"[a-z]", words):  # RF-1 names nothing but its number
        return _roof_by_place(model, tag) if len(model.roofs) > 1 else "Roof"
    return sentence(words if words.endswith("roof") else f"{words} roof")


def _roof_by_place(model: ResolvedModel, tag: str) -> str:
    """A roof whose tag says nothing: the floor it covers, and its side where several do."""
    from typehaus.resolve import compass

    def name(roof) -> str:
        floor = f"{storey_name(roof.storey).lower()} roof".replace("roof roof", "roof")
        beside = [r for r in model.roofs if r.storey == roof.storey
                  and not re.search(r"[a-z]", tag_words(r.tag))]
        if len(beside) < 2:
            return sentence(floor)
        middles = {r.tag: [sum(p[i] for p in r.footprint) / len(r.footprint) for i in (0, 1)]
                   for r in beside}
        off = [middles[roof.tag][i] - sum(m[i] for m in middles.values()) / len(middles)
               for i in (0, 1)]
        side = compass.facade_name((off[0], off[1]), model.plan.project.site)
        return sentence(f"{floor}, {_SIDES[side]}")

    every = [name(roof) for roof in model.roofs]
    found = every[[roof.tag for roof in model.roofs].index(tag)]
    return found if every.count(found) == 1 else f"Roof {tag_words(tag)}"


#: Room words that are initials, not words.
_INITIALS = frozenset({"ESS", "ERV", "HVAC", "WC", "WIC", "AV", "IT"})


def building_words(model: ResolvedModel, tag: str | None) -> str:
    """A building in a word or two: ``House``, ``Garage``, ``Sunken garden``."""
    building = next((b for b in model.plan.buildings() if b.tag == tag), None)
    if building is None or building.kind == "dwelling":
        return "House"
    return sentence((building.name or building.tag).split(",")[0])


def rooms_view(kind: str, level: str, rooms: Iterable[str],
               named: Mapping[str, str] | None = None) -> str:
    """``Enlarged bath plan: main floor, bath 1 and bath 2``; ``named`` is ``Room.name`` by tag."""
    return f"Enlarged {kind} plan: {storey_name(level).lower()}, {rooms_named(rooms, named)}"


def rooms_named(rooms: Iterable[str], named: Mapping[str, str] | None = None) -> str:
    """``bath 1 and bath 2``, inside a sentence."""
    named = named or {}
    names = [named[tag].lower() if tag in named else
             " ".join(word if word in _INITIALS else word.lower() for word in
                      room_display_name(tag).split())
             for tag in rooms]
    return " and ".join([", ".join(names[:-1]), names[-1]] if len(names) > 1 else names)


def slice_title(view) -> str:
    """An authored slice's title, else its tag's words."""
    return view.title or sentence(tag_words(view.tag))


def stair_view(model: ResolvedModel, stair, what: str) -> str:
    several = sum(s.winder_turn is not None for s in model.stairs) > 1
    where = f" from {storey_name(stair.storey).lower()}" if several else ""
    return f"Stair{where} {what}"


def assembly_titles(model: ResolvedModel, details: Iterable[DerivedDetail]) -> dict:
    """``(key, part) -> title`` by build-up, which
    ``detail_names`` shortens; no two alike: same words get what the model says differs (a
    finish, the studs, the floor, the lie of the wall), and a number only failing all of it."""
    details = list(details)
    whole = [d for d in details if d.part is None]
    titles = {d.key: _condition_title(model, d, _assembly_words) for d in whole}
    for refine in (_with_other_layers, _with_studs, _with_floor, _with_ridge, _with_face):
        repeated = {t for t, n in Counter(titles.values()).items() if n > 1}
        for title in repeated:
            alike = [d for d in whole if titles[d.key] == title]
            titles.update(refine(model, alike, title))
    seen: Counter[str] = Counter()
    count = Counter(titles.values())
    for d in whole:
        title = titles[d.key]
        if count[title] > 1:
            seen[title] += 1
            titles[d.key] = f"{title}, type {seen[title]}"
    return {(d.key, d.part): titles[d.key] + (f", enlarged {d.part}" if d.part else "")
            for d in details if d.key in titles}


def _condition_title(model, derived, words) -> str:
    kind = derived.condition.kind.value
    transition = derived.transition
    title = getattr(transition, "title", None) or derived.view.title or ""
    if not title or _TAG.search(title):
        title = _KIND_TITLES.get(kind, kind.replace("_", " ").capitalize())
    title = _by_role(model, derived, title)
    pattern = getattr(transition, "condition_pattern", "") or ""
    if transition is not None and not pattern.startswith(kind):
        title = f"{title} {_KIND_WORDS.get(kind, '')}".rstrip()
    if derived.opening_kind and derived.opening_kind not in title.lower():
        title = f"{title}, {derived.opening_kind}"
    if kind == "roof_ridge":
        roof = derived.key.rpartition(":")[2]
        return f"{title}: {roof_name(model, roof).lower()}"
    named = [words(model, ref) for ref in _assemblies(model, derived)]
    named = [n for i, n in enumerate(named) if n and n not in named[:i]]
    if not named:
        return title
    return f"{title}: " + " over ".join(named)


def _by_role(model, derived, title: str) -> str:
    """"Partition" only where the wall cut carries nothing."""
    wall = _cut_wall(model, derived) if title.startswith("Partition") else None
    role = getattr(model.plan.by_tag(wall.tag), "structural_role", None) if wall else None
    return title.replace("Partition", "Bearing wall", 1) \
        if getattr(role, "value", None) == "bearing" else title


def _assemblies(model, derived) -> list[str]:
    """The cut walls' assemblies, top one first; the key's own order where no wall answers."""
    from typehaus.emit.draw.detail_components.geometry import condition_walls

    bound = [ref for ref in derived.key.rpartition(":")[2].split("|") if ref]
    walls = sorted(condition_walls(model, derived.condition), key=lambda w: -w.z0_m)
    refs = [w.assembly for w in walls if w.assembly in bound]
    return list(dict.fromkeys(refs)) or bound


def _layers(model, ref: str) -> list:
    found = model.plan.library.resolve_assembly(ref)
    return list(found.layers) if found is not None else []


def _assembly_words(model, ref: str) -> str:
    """``2x6 wall with PBR panel``: the structure, then what covers it outdoors."""
    layers = _layers(model, ref)
    core = next((la for la in layers if la.function.value == "structure"), None)
    if core is None:
        return ""
    inches = core.thickness.inches
    depth = f'{round(inches, 1):g}"'
    body = mineral_body(model.plan, core.material_ref)
    # A stated body says concrete or block; a brick wythe keeps its nominal name.
    word = masonry_word(model.plan, core.material_ref) if body else ""
    if word in ("concrete", "block") or any(part in core.material_ref for part in _POURED):
        form = ("ICF" if any("icf" in la.material_ref for la in layers) else
                word or next((name for part, name in _UNIT_WALLS if part in core.material_ref),
                             "concrete"))
        return f"{depth} {form} wall"
    name = f"{_NOMINAL.get(round(inches, 2), depth)} wall"
    cladding = next((la for la in reversed(layers) if la.function.value == "cladding"), None)
    return f"{name} with {_material_words(model, cladding.material_ref)}" if cladding else name


def _material_words(model, ref: str) -> str:
    """A material's name up to its first qualifier."""
    found = model.plan.library.material(ref)
    name = re.split(r"[(,;:—]| - ", found.name if found is not None else "")[0].strip()
    if not name or len(name) > _MAX_MATERIAL_CHARS:
        name = " ".join(p.upper() if len(p) < 4 and not set(p) & set("aeiou") else p
                        for p in ref.split("-") if not p.isdigit())
        name = name.replace("board batten", "board and batten")
    return name if name[:2].isupper() else name[:1].lower() + name[1:]


def _with_other_layers(model, alike, title: str) -> dict[str, str]:
    """Titles told apart by the first layers their look-alikes do not share."""
    refs = {d.key: _assemblies(model, d) for d in alike}
    has = {}
    for key, found in refs.items():
        layers = [la for ref in found for la in _layers(model, ref)]
        framing = {la.material_ref for la in layers if la.function.value == "structure"}
        has[key] = [la.material_ref for la in layers
                    if la.material_ref not in framing and la.thickness.inches > _COATING_IN]
    own = _unshared(has)
    return {key: f"{title}, {_material_words(model, m)}" if m else title
            for key, m in own.items()}


def _unshared(has: dict[str, list[str]]) -> dict[str, str]:
    """The first word of each list the others do not all share, ``""`` for none."""
    shared = set.intersection(*(set(words) for words in has.values()))
    return {key: next((w for w in words if w not in shared), "") for key, words in has.items()}


def _with_studs(model, alike, title: str) -> dict[str, str]:
    """Titles told apart by how the studs stand and what fills between them."""
    has: dict[str, list[str]] = {}
    for d in alike:
        words = has.setdefault(d.key, [])
        for layer in (la for ref in _assemblies(model, d) for la in _layers(model, ref)):
            if layer.framing is not None and layer.framing.layout is PartitionLayout.STAGGERED:
                words.append("staggered studs")
            if layer.framing is not None and layer.cavity:
                words.append("insulated studs")
    return {key: f"{title}, {word}" if word else title for key, word in _unshared(has).items()}


def _cut_wall(model, derived):
    """The wall the detail is cut through, topmost of a stack."""
    from typehaus.emit.draw.detail_components.geometry import condition_walls

    return max(condition_walls(model, derived.condition), key=lambda w: w.z0_m, default=None)


def _told_apart(title: str, words: dict[str, str]) -> dict[str, str]:
    """``title`` with each detail's word, unless they all say the same or one has none."""
    if len(set(words.values())) < 2 or not all(words.values()):
        return {}
    return {key: f"{title}, {word}" for key, word in words.items()}


def _with_ridge(model, alike, title: str) -> dict[str, str]:
    """A wall under a roof: along its ridge, or across it."""
    if any(d.condition.kind.value != "wall_roof" for d in alike):
        return {}
    ridges = {roof.assembly: roof.ridge_direction for roof in model.roofs}
    words = {}
    for d in alike:
        wall = _cut_wall(model, d)
        ridge = next((ridges[ref] for ref in d.key.rpartition(":")[2].split("|")
                      if ref in ridges), None)
        if wall is None or ridge is None:
            return {}
        (ax, ay), (bx, by) = wall.axis
        along = "x" if abs(bx - ax) > abs(by - ay) else "y"
        words[d.key] = "parallel to ridge" if along == ridge else "across ridge"
    return _told_apart(title, words)


def _with_face(model, alike, title: str) -> dict[str, str]:
    """An exterior wall by the face the detail is cut at."""
    from typehaus.emit.draw.elevation import FACE_NAMES
    from typehaus.resolve import compass

    words = {}
    for d in alike:
        wall = _cut_wall(model, d)
        if wall is None or not any(la.function.value == "cladding"
                                   for la in _layers(model, wall.assembly)):
            return {}
        face = compass.facade_name(compass.wall_outward_normal(wall, model),
                                   model.plan.project.site)
        words[d.key] = f"cut at {FACE_NAMES[face]} wall"
    return _told_apart(title, words)


def _with_floor(model, alike, title: str) -> dict[str, str]:
    from typehaus.emit.draw.detail_components.geometry import condition_walls

    where = {d.key: next((w.storey for w in condition_walls(model, d.condition)), None)
             for d in alike}
    if len(set(where.values())) < 2:
        return {}
    return {key: f"{title}, {storey_name(storey).lower()}" if storey else title
            for key, storey in where.items()}
