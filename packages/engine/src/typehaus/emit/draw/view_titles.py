"""What each view of the set is called, in words a plan checker reads.

A tag names an element to this engine; it is not a drawing's name. Storeys, roofs, stairs and
rooms are named off their own words, and a derived detail by its condition and the walls it
cuts ("Rim band: 2x6 wall with PBR panel over 10" concrete wall").
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable
from typing import TYPE_CHECKING

from typehaus.emit.draw.plan_labels import room_display_name

if TYPE_CHECKING:
    from typehaus.emit.draw.details import DerivedDetail
    from typehaus.resolve.model import ResolvedModel

#: Storey names that already say what the place is and take no "floor".
_PLACES = ("basement", "attic", "garage", "crawl", "roof", "deck", "loft", "foundation",
           "floor", "level", "entry", "court", "yard")

#: Actual dressed depth, inches, to the name a framer uses.
_NOMINAL = {1.5: "2x2", 2.5: "2x3", 3.5: "2x4", 5.5: "2x6", 7.25: "2x8", 9.25: "2x10",
            11.25: "2x12"}
_POURED = ("concrete", "cmu", "block", "masonry")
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


def roof_name(model: ResolvedModel, tag: str) -> str:
    dormers = {d.roof for d in model.plan.elements_of_kind("Dormer")}
    if tag in dormers and len(dormers) == 1:
        return "Dormer roof"
    words = tag_words(tag)
    names = Counter(tag_words(roof.tag) for roof in model.roofs)
    if names[words] > 1:  # two roofs reading alike keep their codes apart
        words = " ".join(re.split(r"[-_]+", tag)[1:]).lower()
    return sentence(words if words.endswith("roof") else f"{words} roof")


#: Room words that are initials, not words.
_INITIALS = frozenset({"ESS", "ERV", "HVAC", "WC", "WIC", "AV", "IT"})


def rooms_view(kind: str, level: str, rooms: Iterable[str]) -> str:
    """``Enlarged bath plan: main floor, bath1 and bath2``."""
    names = [" ".join(word if word in _INITIALS else word.lower() for word in
                      re.sub(r"(?<=[A-Z])(?=\d)", " ", room_display_name(tag).upper()).split())
             for tag in rooms]
    listed = " and ".join([", ".join(names[:-1]), names[-1]] if len(names) > 1 else names)
    return f"Enlarged {kind} plan: {storey_name(level).lower()}, {listed}"


def slice_title(view) -> str:
    """An authored slice's title, else its tag's words."""
    return view.title or sentence(tag_words(view.tag))


def stair_view(model: ResolvedModel, stair, what: str) -> str:
    several = sum(s.winder_turn is not None for s in model.stairs) > 1
    where = f" from {storey_name(stair.storey).lower()}" if several else ""
    return f"Stair{where} {what}"


def detail_titles(model: ResolvedModel, details: Iterable[DerivedDetail]) -> dict:
    """``(key, part) -> title``, no two alike: same words get the finishes that differ, then
    the floor, then a number."""
    details = list(details)
    whole = [d for d in details if d.part is None]
    titles = {d.key: _condition_title(model, d, _assembly_words) for d in whole}
    for refine in (_with_other_layers, _with_floor):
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
    if any(word in core.material_ref for word in _POURED):
        form = "ICF" if any("icf" in la.material_ref for la in layers) else "concrete"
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
    shared = set.intersection(*(set(materials) for materials in has.values()))
    out = {}
    for key, materials in has.items():
        own = [_material_words(model, m) for m in dict.fromkeys(materials) if m not in shared]
        out[key] = f"{title}, {own[0]}" if own else title
    return out


def _with_floor(model, alike, title: str) -> dict[str, str]:
    from typehaus.emit.draw.detail_components.geometry import condition_walls

    where = {d.key: next((w.storey for w in condition_walls(model, d.condition)), None)
             for d in alike}
    if len(set(where.values())) < 2:
        return {}
    return {key: f"{title}, {storey_name(storey).lower()}" if storey else title
            for key, storey in where.items()}
