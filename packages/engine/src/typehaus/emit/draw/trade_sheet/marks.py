"""One name for a thing on the plan and in its schedule: DT4, SA12, M3, circuit A-14, CO2.

Marks run in reading order over the whole house, so a plan and its schedule count alike.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable, Mapping

from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.plan_labels import room_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

DASH = "—"
SYSTEM_WORDS = {"supply": "Supply", "return": "Return", "exhaust": "Exhaust",
                "outdoor_air": "Outdoor air", "transfer": "Transfer",
                "stale_air": "Stale air to ERV"}      # ``duct_flow.air_of``'s own, no system
_SYSTEM_ORDER = ("supply", "return", "exhaust", "outdoor_air")
_TERMINAL = {"supply": "SA", "return": "RA", "exhaust": "EA", "dryer": "EA",
             "outdoor_air": "OA", "transfer": "TA"}

PIPE_WORDS = {"water_cold": "cold water", "water_hot": "hot water", "drain": "drain",
              "vent": "vent", "sump_discharge": "sump discharge", "refrigerant": "refrigerant",
              "flue": "flue", "combustion_air": "combustion air", "gas": "gas"}
BOND_WORDS = {"gec": "Grounding electrode conductor", "bonding_jumper": "Bonding jumper",
              "ibt": "Intersystem bond", "water_bond": "Water pipe bond",
              "counterpoise": "Counterpoise", "down_lead": "Solar down-lead"}

GEAR = ("junction_box", "disconnect", "meter", "spd")


def pipe_size(metres: float) -> str:
    from typehaus.emit.draw.plumbingplan import _nominal

    return _nominal(metres / M_PER_IN)


def storey_order(model: ResolvedModel) -> dict[str, int]:
    """Storey tag -> the rank of its level, lowest first."""
    return {storey.tag: rank for rank, (_primary, here) in enumerate(model.plan.levels())
            for storey in here}


def _numbered(items: Iterable, key: Callable, letter: Callable[..., str]) -> dict[str, str]:
    count: dict[str, int] = {}
    out: dict[str, str] = {}
    for item in sorted(items, key=key):
        head = letter(item)
        count[head] = count.get(head, 0) + 1
        out[item.tag] = f"{head}{count[head]}"
    return out


def duct_marks(model: ResolvedModel) -> dict[str, str]:
    from typehaus.emit.draw.hvacplan import duct_storeys

    order, on = storey_order(model), duct_storeys(model)
    system = {name: rank for rank, name in enumerate(_SYSTEM_ORDER)}
    return _numbered(model.ducts, lambda d: (
        order.get(on.get(d.uid, d.storey), 0), system.get(d.system, 9), d.tag), lambda _d: "DT")


def terminal_marks(model: ResolvedModel) -> dict[str, str]:
    order = storey_order(model)
    where = {e.tag: order.get(s.tag, 0) for s in model.plan.storeys
             for e in model.plan.storey_elements(s.tag)}
    return _numbered((e for e in model.plan.elements_of_kind("Register")),
                     lambda e: (where.get(e.tag, 0), e.tag),
                     lambda e: _TERMINAL[e.kind.value])


def equipment_marks(model: ResolvedModel) -> dict[str, str]:
    """Every machine and plenum, M1 up."""
    order = storey_order(model)
    where = {e.tag: order.get(s.tag, 0) for s in model.plan.storeys
             for e in model.plan.storey_elements(s.tag)}
    return _numbered((e for e in model.plan.elements_of_kind("Equipment")),
                     lambda e: (where.get(e.tag, 0), e.tag), lambda _e: "M")


def panel_letters(model: ResolvedModel) -> dict[str, str]:
    """Panel tag -> A, B, C ... in the order the panel schedule prints them."""
    refs = [c.panel_ref for c in model.plan.library.circuits if c.panel_ref]
    boards = {t.tag for t in model.plan.library.electrical_device_types if t.spaces}
    refs += [e.tag for e in _devices(model, "panel") if e.type_ref in boards]
    return {tag: chr(ord("A") + i) for i, tag in enumerate(dict.fromkeys(refs))}


def _devices(model: ResolvedModel, *kinds: str) -> list:
    return [e for s in model.plan.storeys for e in model.plan.storey_elements(s.tag)
            if e.element_kind == "ElectricalDevice" and e.kind.value in kinds]


def _device_marks(model: ResolvedModel, head: str, *kinds: str) -> dict[str, str]:
    order = storey_order(model)
    where = {e.tag: order.get(s.tag, 0) for s in model.plan.storeys
             for e in model.plan.storey_elements(s.tag)}
    return _numbered(_devices(model, *kinds), lambda e: (where[e.tag], e.tag), lambda _e: head)


def switch_marks(model: ResolvedModel) -> dict[str, str]:
    return _device_marks(model, "LS", "switch")


def luminaire_marks(model: ResolvedModel) -> dict[str, str]:
    """Luminaire type tag -> its authored mark, else L1 up over the types the house uses."""
    from typehaus.model.electrical import luminaire_types

    types = luminaire_types(model.plan.library)
    used = {e.type_ref for e in model.plan.elements_of_kind("ElectricalDevice")}
    used |= {r.type_ref for r in model.light_runs}
    out = {tag: t.type_mark for tag, t in types.items() if t.type_mark}
    taken = set(out.values())
    free = (f"L{n}" for n in range(1, 10_000) if f"L{n}" not in taken)
    out.update({tag: next(free) for tag in sorted(set(types) & used - set(out))})
    return out


def led_gear_marks(model: ResolvedModel) -> dict[str, str]:
    """24 V drivers DR1 up, controllers LC1 up."""
    return {**_device_marks(model, "DR", "led_driver"),
            **_device_marks(model, "LC", "led_controller")}


def gear_marks(model: ResolvedModel) -> dict[str, str]:
    """Boxes, disconnects, the meter, surge devices and cabinets that are no panelboard: E1."""
    boards = panel_letters(model)
    order = storey_order(model)
    where = {e.tag: order.get(s.tag, 0) for s in model.plan.storeys
             for e in model.plan.storey_elements(s.tag)}
    return _numbered((e for e in _devices(model, *GEAR, "panel") if e.tag not in boards),
                     lambda e: (where[e.tag], e.tag), lambda _e: "E")


def data_marks(model: ResolvedModel) -> dict[str, str]:
    return _device_marks(model, "LV", "data_outlet")


def conduit_marks(model: ResolvedModel) -> dict[str, str]:
    """Every run someone laid out; a box's own sleeve is not one."""
    order = storey_order(model)
    return _numbered((r for r in model.conduits if r.derived is None),
                     lambda r: (order.get(r.storey, 0), r.service or "~", r.tag), lambda _r: "CD")


def ground_marks(model: ResolvedModel) -> dict[str, str]:
    """Electrodes G1 up."""
    g = model.grounding
    return {} if g is None else _numbered(g.electrodes, lambda e: e.tag, lambda _e: "G")


def circuit_marks(model: ResolvedModel) -> dict[str, str]:
    """``A-14``: panel and breaker space; a lower-case letter where no space is assigned."""
    letters = panel_letters(model)
    spare: dict[str, int] = {}
    out = {}
    for circuit in model.plan.library.circuits:
        letter = letters.get(circuit.panel_ref or "", "")
        if circuit.slot is not None:
            place = str(circuit.slot)
        else:
            spare[letter] = spare.get(letter, 0) + 1
            place = _letters(spare[letter])
        out[circuit.tag] = f"{letter}-{place}" if letter else place
    return out


def circuit_example(found: Iterable[str], lead: str = "Circuit ") -> str:
    """How a circuit mark reads, said of the first one that has a space."""
    spaced = [m.split("-") for m in found if m.count("-") == 1 and m.split("-")[1].isdigit()]
    if not spaced:
        return ""
    letter, space = min(spaced, key=lambda m: (m[0], int(m[1])))
    return f"{lead}{letter}-{space} is panel {letter}, space {space}."


def _letters(n: int) -> str:
    out = ""
    while n:
        n, rest = divmod(n - 1, 26)
        out = chr(ord("a") + rest) + out
    return out


def cleanout_marks(model: ResolvedModel) -> dict[str, str]:
    order = storey_order(model)
    return _numbered(model.drain_cleanouts, lambda c: (order.get(c.storey, 0), c.tag),
                     lambda _c: "CO")


def sleeve_marks(model: ResolvedModel) -> dict[str, str]:
    order = storey_order(model)
    return _numbered(model.sleeves, lambda s: (order.get(s.storey, 0), s.tag), lambda _s: "SL")


# ------------------------------------------------------------------------- words
def equipment_name(model: ResolvedModel, element) -> str:
    """The type's name up to its first comma."""
    types = {t.tag: t for t in model.plan.library.equipment_types}
    name = getattr(types.get(element.type_ref or ""), "name", "") or ""
    head = name.split(",")[0].split(" with ")[0].strip()
    return re.sub(r"\s*\([^)]*\)", "", head) or element.kind.value.replace("_", " ").capitalize()


def names_by_tag(model: ResolvedModel) -> Mapping[str, str]:
    """What a schedule calls each thing it refers to, by tag."""
    words: dict[str, str] = {r.tag: room_name(model, r.tag).capitalize() for r in model.rooms}
    marks = {**equipment_marks(model), **duct_marks(model), **terminal_marks(model),
             **circuit_marks(model), **switch_marks(model), **led_gear_marks(model),
             **data_marks(model)}
    for element in model.plan.elements_of_kind("Equipment"):
        words[element.tag] = f"{equipment_name(model, element)} ({marks[element.tag]})"
    for tag, letter in panel_letters(model).items():
        words[tag] = f"Panel {letter}"
    for tag, mark in marks.items():
        words.setdefault(tag, mark)
    library = model.plan.library
    for kinds, catalog in (("Fixture", library.fixture_types),
                           ("Appliance", library.appliance_types)):
        types = {t.tag: t for t in catalog}
        for element in model.plan.elements_of_kind(kinds):
            product = types.get(element.type_ref or "")
            if product is not None:
                words[element.tag] = fixture_name(product)
    devices = {t.tag: t for t in library.electrical_device_types}
    for element in model.plan.elements_of_kind("ElectricalDevice"):
        product = devices.get(element.type_ref or "")
        words.setdefault(element.tag, getattr(product, "name", "").split(",")[0]
                         or element.kind.value.replace("_", " "))
    for tag, mark in conduit_marks(model).items():
        words[tag] = f"Conduit {mark}"
    for tag, mark in ground_marks(model).items():
        words[tag] = f"Electrode {mark}"
    for run in model.pipe_runs:
        kind = PIPE_WORDS.get(run.system, run.system.replace("_", " "))
        words[run.tag] = f"{pipe_size(run.diameter_m)} {kind} pipe"
    for footing in model.plan.elements_of_kind("Footing"):
        words[footing.tag] = "footing"
    for module in model.solar_panels:
        words[module.tag] = "Solar module"
    for bond in model.grounding.bonds if model.grounding is not None else ():
        words[bond.tag] = BOND_WORDS.get(bond.role, bond.role.replace("_", " "))
    return words


def fixture_name(product) -> str:
    return re.sub(r"\s*\([^)]*\)", "", (product.name or "").split(",")[0]).strip() or "Fixture"


#: A symbol's or name's word, first match; a plan says what stands there, P-601 which one.
_KINDS = (("toilet", "Water closet"), ("tub-shower", "Tub and shower"), ("shower", "Shower"),
          ("tub-filler", "Tub filler"), ("tub", "Bathtub"), ("laundry-sink", "Utility sink"),
          ("kitchen-sink", "Kitchen sink"), ("vanity", "Lavatory"), ("lavatory", "Lavatory"),
          ("washer-dryer", "Washer and dryer"), ("dishwasher", "Dishwasher"),
          ("washer", "Washer"), ("floor-drain", "Floor drain"),
          ("top-freezer-refrigerator", "Refrigerator"))
_NAMED = (("yard hydrant", "Yard hydrant"), ("wall hydrant", "Wall hydrant"),
          ("hydrant", "Hydrant"), ("disposer", "Disposer"), ("dishwasher", "Dishwasher"),
          ("drop-in bath", "Bathtub"), ("bathtub", "Bathtub"), ("freezer", "Freezer"),
          ("refrigerator", "Refrigerator"), ("microwave", "Microwave"), ("hood", "Hood"),
          ("range", "Range"))


def fixture_word(product) -> str:
    symbol, name = getattr(product, "plan_symbol", None) or "", fixture_name(product)
    if "sink" in name.lower() and "lavatory" in symbol:
        return "Bar sink" if "bar sink" in name.lower() else "Sink"
    return next((word for key, word in _KINDS if key in symbol), None) or next(
        (word for key, word in _NAMED if key in (product.name or "").lower()), name)


def fixture_words(model: ResolvedModel) -> dict[str, str]:
    """Every fixture's and appliance's plain word, by tag."""
    library = model.plan.library
    types = {t.tag: t for t in (*library.fixture_types, *library.appliance_types)}
    return {e.tag: fixture_word(types[e.type_ref]) for kind in ("Fixture", "Appliance")
            for e in model.plan.elements_of_kind(kind) if e.type_ref in types}


_TAG = re.compile(r"\b[A-Z]{1,5}(?:-[A-Z0-9]+){1,6}\b")
_URL = re.compile(r"(?:https?://)?\b[\w-]+(?:\.[\w-]+)*\.(?:com|org|net|gov|ca)\b(?:/[^\s,;)]*)?")
_NOTE_FILE = re.compile(r"[,;:]?\s*\bnotes/[\w./-]+\.md\b(?:\s+(?:s\.|section|lines?)\s*[\d.–-]+)?")
_SHOP_PART = re.compile(r"\b(?:Project fabrication )?TH-[A-Z0-9-]+\s*")
_SPELT = (("centre", "center"), ("centred", "centered"), ("vapour", "vapor"), ("colour", "color"),
          ("aluminium", "aluminum"))
_ASIDE = re.compile(r"\s*\((?:[^()]*\b(?:owner|read|refused|proofread)\b[^()]*)\)")


def plain(text: str, names: Mapping[str, str]) -> str:
    """``text`` with every model tag as its printed name; web addresses, files and the
    author's asides dropped."""
    text = _URL.sub("", _NOTE_FILE.sub("", _ASIDE.sub("", text)))

    def named(match: re.Match) -> str:
        return names.get(match.group(0), match.group(0))

    text = _SHOP_PART.sub("shop fabricated ", text)
    text = _TAG.sub(named, text)
    for ours, printed in reversed(_SPELT):
        text = re.sub(rf"\b{ours}\b", printed, text)
    text = re.sub(r"\(\s*[,;:]?\s*\)", "", text)
    return re.sub(r"\s+([,;.)])", r"\1", re.sub(r"\s{2,}", " ", text)).strip(" ,;:")


def brief(text: str) -> str:
    """A description's first clause: what a plan's short list needs."""
    head = re.split(r"\s*\(|;|, (?=dedicated|NEC)|\. ", text)[0].strip()
    return re.sub(r"\s+—\s+", ": ", head)


#: How a source was checked, which is the author's record and no reader's.
_CHECKED = re.compile(r"[;,]?\s*proofread against.*$", re.S)


def citation(text: str) -> str:
    """A catalog note's source whole, less how it was checked; a dash where the note
    names no document, table or practice."""
    cleaned = plain(_CHECKED.sub("", text), {}).replace(" :", ":")
    return cleaned if re.search(r"\d", cleaned) else DASH


def room_words(model: ResolvedModel, tag: str | None) -> str:
    """``CHILD N`` -> ``Child N``: a letter alone keeps its capital."""
    return re.sub(r"\b[a-z]\b", lambda m: m.group(0).upper(),
                  room_name(model, tag).capitalize()) if tag else DASH


def duct_size(duct) -> str:
    """``6"`` round, ``18x8`` rectangular, inches."""
    if duct.diameter_m is not None:
        return f'{duct.diameter_m / M_PER_IN:.0f}"'
    return f"{_near(duct.width_m)}x{_near(duct.depth_m)}"


def _near(metres: float) -> str:
    return f"{round(metres / M_PER_IN * 4) / 4:g}"


def at_level(model: ResolvedModel, storey: str) -> ResolvedModel:
    return model_at_level(model, storey)


def mark_key(mark: str) -> tuple[str, int, str]:
    """``DT2`` before ``DT10``."""
    found = re.match(r"(\D*)(\d+)(.*)", mark)
    return (found.group(1), int(found.group(2)), found.group(3)) if found else (mark, 0, "")
