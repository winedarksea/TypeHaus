"""S-602: every structural connector and fastener by the mark the framing plans point at."""

from __future__ import annotations

import re
from collections.abc import Sequence

from shapely.geometry import Polygon

from typehaus.emit.draw.braced_wall_marks import hold_downs, sheet_lines
from typehaus.emit.draw.foundation_holds import cast_holds
from typehaus.emit.draw.foundation_marks import mark_list
from typehaus.emit.draw.foundation_views import view_at
from typehaus.emit.draw.hardware_marks import (
    BASE,
    FAMILIES,
    FASTENER,
    HANGER,
    TIE,
    HardwareItem,
    hardware_items,
)
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.open_items import OpenItem, open_cell, open_items_table
from typehaus.emit.draw.roof_framing_level import roof_sheet
from typehaus.emit.draw.schedule_block import ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.opening_facts import product_name, short_name
from typehaus.emit.draw.structural_words import member_words
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import roof_name, sentence
from typehaus.hardware import roles
from typehaus.hardware.catalog import hardware_by_model
from typehaus.resolve.model import ResolvedModel

_USUAL_MAKER = "Simpson Strong-Tie"
_COLUMNS = ("MARK", "PART", "DESCRIPTION", "USED FOR", "FASTEN WITH", "SHOWN ON", "QTY")
_FASTENERS = ("MARK", "PART", "DESCRIPTION", "USED FOR", "QTY")
#: Take-off scopes in the words of the framer who meets them.
_SCOPES = {
    "hung framing": "Joists and beams hung on their carrier",
    "joist bearing": "Joist ends on a sill or beam",
    "trimmer bearing": "Trimmer ends on a sill",
    "wall-top blocking station": "Joists and blocking to the wall top plate",
    "slat brace centre post tie": "Slat screen brace, center post",
    "slat brace connector": "Slat screen brace, each slat end",
    "slat brace plate screw": "Slat screen brace plates",
    "beam on post": "Beam end to the post under it",
    "sill plate on concrete": "Sill plate to concrete",
    "sill plate on block": "Sill plate to block, grouted into a cell",
    "sill plate on concrete and block": "Sill plate to concrete, or grouted into a block cell",
    "post base": "Post to its base",
    "post base anchor": "Post base to concrete",
    "partition plate on slab": "Partition plate to the slab",
    "stacked wall": "Wall above to wall below, over the floor edge",
    "roof truss bearing": "Each truss at each bearing wall",
    "rafter bearing": "Each rafter end",
    "gable end wall": "Gable wall to the end rafter or truss",
    "gable raked plate": "Gable wall studs to its raked plate",
    "roof ridge": "Each rafter pair, over the ridge",
    "wall on floor band": "Bottom plate to the floor edge",
    "framed exterior wall": "Exterior wall studs to the top plate",
    "suspension anchor": "Hang point in the framing above",
    "diaphragm blocking end angles": "Roof collector blocks and joint nailers, each end",
    "diaphragm joint strap nails": "Straps across the roof joint",
    "diaphragm 8d nails": "Roof deck and nailers at the roof joint",
    "connector fasteners": "In the connectors",
    "connector site bolts": "In the connectors",
    "sheathing nails": "Sheathing and subfloor",
    "treated framing nails (allowance)": "Treated or exposed framing",
    "girt door sill beam seats": "Door sill beam seats on the wall girts",
    "partition top plate, blocking between parallel members": "Partition tops",
    "partition top plate, perpendicular framing above": "Partition tops",
    "partition top plate, under a parallel member": "Partition tops",
    "eave blocking ends": "Eave blocking to the rafters and gable studs",
    "eave blocking to plate": "Eave blocking to the wall plate",
    "exterior wall furring": "Furring through wall foam",
    "stair stringer spacers": "Stair stringer spacers to the wall studs",
    "stair boards on studs": "Stair landing boards and ledgers, at every stud crossed",
    "stair boards on concrete": "Stair landing boards on the concrete wall",
    "ridge plate": "Ridge plate to the wall under it",
    "girt wall blocks": "Wall girts and blocks to the studs. Drive each screw on the stud's "
                        "centerline, not the block's",
    "eave gutter girt standoffs": "Eave girt standoffs to the eave blocking",
}
_KINDS = {"FloorSystem": "joists", "FloorOpening": "opening framing", "FoundationWall":
          "concrete", "Wall": "wall", "Beam": "beam", "Post": "post", "Roof": "roof framing",
          "Stair": "stair stringers", "Slab": "slab", "Footing": "footing"}
_EVERYWHERE = frozenset({roles.ROLE_STUD_PLATE_TIE, roles.ROLE_COIL_STRAP,
                         roles.ROLE_SLAB_PLATE_PIN})
#: The twelve nails a double-bevel ridge plate detail names (Weyerhaeuser TJ-4000, R14/R14W);
#: the strap's own row fills fourteen.
_INSTALLED = {roles.ROLE_RIDGE_PLATE_STRAP: '(12) 10d, 0.148" x 1 1/2", 2 3/8" end distance'}
_SOURCE = re.compile(r"\s*\((?:[^()]|\([^()]*\))*\b(?:ESR|[Ff]ootnote|Table|fn|p\.|§)"
                     r"(?:[^()]|\([^()]*\))*\)")


def hardware_tables(model: ResolvedModel) -> list[ScheduleBlock]:
    """The connectors by family, the fasteners, then guards, stiffeners and open items.

    How each count was made stays on ``hardware_takeoff``'s own rows.
    """
    every = hardware_items(model)
    items = [item for item in every if item.count]
    shown = memo(model, "hardware_shown", lambda: _shown_on(model))
    cast, holds = _cast_on(model), _holds(model)
    names = {item.part: item.mark for item in items if item.family == FASTENER}
    out: list[ScheduleBlock] = []
    for family, title in FAMILIES:
        mine = [item for item in items if item.family == family]
        if not mine:
            continue
        if family == FASTENER:
            sheet = view_index(model).cite("schedule.fasteners")
            out.append(ScheduleTable(title, _FASTENERS[:-1], tuple(
                (item.mark, _part(item), _description(item, True), _used_for(model, item))
                for item in mine), notes=(f"Quantities: {sheet}.",) if sheet else ()))
            continue
        out.append(ScheduleTable(title, _COLUMNS, tuple(
            (item.mark, _part(item), _description(item), _used_for(model, item),
             fasten_words(model, item, names), _sheets(model, item, shown, cast, holds),
             _count(item))
            for item in mine)))
    if out:
        first = out[0]
        out[0] = ScheduleTable(first.title, first.columns, first.rows, notes=_table_notes())
    out += [railing_hardware_table(model), stiffener_table(model)]
    out = [table for table in out if table.rows]
    if (gaps := open_items_table(model, _open_items(model, every))) is not None:
        out.append(gaps)
    return out


def fastener_takeoff(model: ResolvedModel) -> list[ScheduleBlock]:
    """S-604: the loose fasteners to buy, by S-602's marks."""
    items = [item for item in hardware_items(model) if item.family == FASTENER]
    rows = tuple((item.mark, _part(item), _description(item, True), _used_for(model, item),
                  _count(item)) for item in items)
    guessed = mark_list(item.mark for item in items
                        if any("(allowance)" in row["scope"] for row in item.rows))
    return [ScheduleTable("FASTENERS TO BUY", _FASTENERS, rows, notes=(
        "Quantities have no waste added.",
        *((f"{guessed}: an estimate from the length of treated and exposed framing, not a "
           "count.",) if guessed else ())))] if rows else []


def _table_notes() -> tuple[str, ...]:
    return (f"Parts are {_USUAL_MAKER} unless another maker is named. Marks are the ones on the "
            "framing plans: HG hanger, BC post base or cap, AN anchor, TS tie or strap, "
            "FS fastener.",
            "Install each part by its maker's instructions. \"By maker\" under Fasten with: this "
            "set states no nail or screw count.",
            'A dash under Shown on: no plan marks the part. Used for says where it goes.')


def _part(item: HardwareItem) -> str:
    return item.part if re.search(r"\d", item.part) and item.part[:1].isupper() or \
        item.manufacturer == _USUAL_MAKER else "—"


def _count(item: HardwareItem) -> str:
    if item.unit == "each":
        return f"{item.count:,}"
    plural = "" if item.count == 1 else "es" if item.unit.endswith("x") else "s"
    return f"{item.count:,} {item.unit}{plural}"


def _description(item: HardwareItem, length: bool = False) -> str:
    text = inch_marks(item.name)
    if length and (sizes := [s for s in item.sizes if re.fullmatch(r"[\d.]+ in", s)]):
        text += f", {inch_marks(sizes[0])} long"
    if item.manufacturer not in ("", "generic", "(lumber)", _USUAL_MAKER):
        text += (", shop-made" if item.manufacturer == "fabricated" else
                 f" ({item.manufacturer})")
    return text


def inch_marks(text: str) -> str:
    return re.sub(r"(?<=\d) ?in\b\.?(?! o\.?c)", '"', text)


def _used_for(model: ResolvedModel, item: HardwareItem) -> str:
    words = [scope_words(row["scope"]) for row in item.rows if row["scope"] != "modeled connector"]
    if any(row["scope"] == "modeled connector" for row in item.rows):
        words += _joined_kinds(model, item.part)
    return "; ".join(dict.fromkeys(words))


def scope_words(scope: str) -> str:
    return _SCOPES.get(scope, scope[:1].upper() + scope[1:])


def _joined_kinds(model: ResolvedModel, part: str) -> list[str]:
    """What the authored connectors of ``part`` join, in words."""
    out: dict[str, None] = {}
    for connector in model.plan.elements_of_kind("Connector"):
        if connector.size != part:
            continue
        kinds = [_KINDS[k] for t in connector.connects[:2]
                 if (k := getattr(model.plan.by_tag(t), "element_kind", "")) in _KINDS]
        text = " to ".join(kinds) if len(kinds) != 1 else f"at the {kinds[0]}"
        out[text[:1].upper() + text[1:]] = None
    return [text for text in out if text]


def fasten_words(model: ResolvedModel, item: HardwareItem, marks: dict[str, str]) -> str:
    """The fasteners one connector takes, by their marks where S-602 schedules them."""
    from typehaus.hardware.catalog import allowable_for_model
    from typehaus.hardware.connector_fastening import connector_fastening

    for role, words in _INSTALLED.items():
        if any(row["role"] == role for row in item.rows):
            return words
    if (nails := _joint_nails(model, item, marks)) is not None:
        return nails
    schedule = connector_fastening(item.part)
    if schedule is not None and schedule.fasteners:
        return "; ".join(f"({n}) {marks.get(name, name)} into {_into(model, into)}"
                         for n, name, into in schedule.fasteners)
    if schedule is not None and schedule.site_bolts:
        return "; ".join(f'({b.per_leg}) {b.diameter_in:g}" {b.kind}' + (
            f', {b.min_length_in:g}" long' if b.min_length_in else "")
            for b in schedule.site_bolts).replace('0.75"', '3/4"')
    allowable = allowable_for_model(item.part, model.plan)
    text = _SOURCE.sub("", allowable.fasteners if allowable is not None else "")
    text = text.removeprefix("by nail count — ")
    text = re.split(r"; |: |\. (?=[A-Z0-9])", text)[0].strip().rstrip(".")
    text = re.sub(r"(^|and |or )(\d+) - ", r"\1(\2) ", text)
    text = re.sub(r" \([A-Z]+-[A-Z]?\d+\)|, by the [\w-]+ table", "", text)
    text = text.replace("l_e", "embedded")
    text = text[:1].upper() + text[1:]
    return inch_marks(text) if text else "By maker"


def _into(model: ResolvedModel, words: str) -> str:
    """A leg's member, with a wall's tag dropped from an authored one."""
    kept = [w for w in words.split() if model.plan.by_tag(w) is None]
    return " ".join(kept) or words


def _joint_nails(model: ResolvedModel, item: HardwareItem, marks: dict[str, str]) -> str | None:
    """A strap across a roof joint takes the nails that joint's detail states."""
    for roof in model.plan.elements_of_kind("Roof"):
        delivery = getattr(getattr(roof, "diaphragm", None), "delivers_to", None)
        if delivery is None or delivery.joint_nailing is None:
            continue
        if any(getattr(model.plan.by_tag(t), "size", None) == item.part
               for t in delivery.joint_refs):
            nail = next((name for name in marks if "strap" in name or "short" in name), "")
            each = delivery.joint_nailing.strap_nails_each_end
            where = roof_sheet(model, roof.tag)
            return (f"({2 * each}) {marks.get(nail, 'nails')}, the {each} outermost holes at each "
                    f"end" + (f", per {where}" if where else ""))
    return None


def _shown_on(model: ResolvedModel) -> dict[str, dict[str, None]]:
    """``part -> the framing views`` whose plans mark or schedule it."""
    from typehaus.emit.draw.framing_hardware import level_hardware
    from typehaus.emit.draw.framing_levels import framed_levels
    from typehaus.emit.draw.roof_framing_level import roof_frame, roof_groups, roof_view_id
    from typehaus.emit.draw.roof_framing_schedule import roof_hardware

    level_of = {s.tag: primary.tag for primary, here in model.plan.levels() for s in here}
    out: dict[str, dict[str, None]] = {}
    for storey in dict.fromkeys(floor.storey for floor in model.floors):
        if levels := framed_levels(model, storey):
            for place in level_hardware(model, levels):
                out.setdefault(place.part, {})[f"framing.{level_of.get(storey, storey)}"] = None
    for tags in roof_groups(model):
        frame = roof_frame(model, tags)
        for place in roof_hardware(model, frame)[0] if frame is not None else ():
            out.setdefault(place.part, {})[roof_view_id(tags)] = None
    return out


def _sheets(model: ResolvedModel, item: HardwareItem, shown: dict[str, dict[str, None]],
            cast: dict[str, dict[str, None]], holds: dict[str, list[tuple[str, str]]]) -> str:
    views = {**cast.get(item.part, {}), **shown.get(item.part, {})}
    marks: list[str] = []
    for view, held in holds.items():
        if mine := [mark for part, mark in held if part == item.part]:
            views[view] = None
            marks += mine
    found = view_index(model).span(views)
    if found and marks:
        return f"{found}: {mark_list(marks)}"
    return found or ("Typical" if {row["role"] for row in item.rows} & _EVERYWHERE else "—")


def _cast_on(model: ResolvedModel) -> dict[str, dict[str, None]]:
    """``part -> the foundation views`` that set it before a pour, a bolt's hold-down with it."""
    out: dict[str, dict[str, None]] = {}
    for solid in model.solids:
        if solid.category == "connector_embedded" and solid.product:
            view = view_at(model, Polygon(solid.outline).centroid.y)
            out.setdefault(solid.product, {})[view] = None
    for hold in cast_holds(model):
        for part in filter(None, (hold.anchor, hold.carries)):
            out.setdefault(part, {})[view_at(model, hold.at[1])] = None
    return out


def _holds(model: ResolvedModel) -> dict[str, list[tuple[str, str]]]:
    """``braced wall view -> (part, HD mark)`` of its hold-downs and the bolts under them."""
    return {f"bracing.{primary.tag}": [
        (part, hold.mark)
        for hold in hold_downs(model, primary.tag, sheet_lines(model, primary.tag))
        for part in (hold.part, hold.anchor) if part] for primary, _here in model.plan.levels()}


def _open_items(model: ResolvedModel, items: Sequence[HardwareItem]) -> list[OpenItem]:
    """Parts named by their series only: no size has been picked."""
    bare = [item for item in items if item.family in (HANGER, BASE, TIE)
            and item.manufacturer == _USUAL_MAKER and not re.search(r"\d", item.part)
            and not _complete(model, item.part)]
    return [OpenItem(f"{item.mark} ({item.part}), {item.count} places: no size is picked. Pick the "
                     "size for the member it holds.", "Designer, before ordering")
            for item in bare] + [
        OpenItem(f"{scope_words(row['scope'].partition(', NOT BILLED')[0])}: no listed part fits. "
                 "Pick one.", "Designer, before ordering")
        for item in items if not item.count for row in item.rows]


def _complete(model: ResolvedModel, part: str) -> bool:
    found = hardware_by_model(part, model.plan)
    return found is not None and found.model == part and found.complete_model


def railing_hardware_table(model: ResolvedModel) -> ScheduleTable:
    """Guard and handrail mounts and their fasteners (S3-107), off the drawn parts; the
    detail is the guard sheet."""
    from typehaus.emit.draw.schedules.guard_schedule import HANDRAIL, POST_MOUNT
    from typehaus.takeoff.railing_hardware import UNTYPED, railing_hardware_rows

    names = {t.tag: short_name(t.name) for t in model.plan.library.railing_types}
    found: dict[tuple, int] = {}
    where: dict[tuple, dict[str, None]] = {}
    for row in railing_hardware_rows(model):
        product = model.plan.library.product(row["product"])
        bare, mount = row["type"] == UNTYPED, str(row["part"]).startswith("post mount")
        roles = {sentence(model.plan.by_tag(tag).role.replace("_", " "))
                 for tag in row["railings"]}
        key = ("Post mount" if mount else _sentence(row["part"]),
               product_name(model, row["product"]) if product is not None else
               row["product"] if row["product"] != "—" or not (bare or mount) else
               open_cell(POST_MOUNT if mount else HANDRAIL),
               re.sub(r",? note §?\S+", "", row["size"]))
        found[key] = found.get(key, 0) + row["count"]
        where.setdefault(key, {}).update(dict.fromkeys(
            sorted(roles) if bare else [names.get(row["type"], "Guard")]))
    detail = view_index(model).cite("detail.guards")
    return ScheduleTable("GUARD AND HANDRAIL HARDWARE",
                         ("PART", "PRODUCT", "SIZE", "USED ON", "QTY"),
                         tuple((*key, "; ".join(where[key]), f"{count:,}")
                               for key, count in found.items()),
                         notes=(f"{detail} draws each guard and handrail.",) if detail else ())


def _sentence(text: str) -> str:
    return text[:1].upper() + text[1:].replace("kdat", "treated")


def stiffener_table(model: ResolvedModel) -> ScheduleTable:
    """I-joist bearing stiffener pairs by roof and end (``resolve/framing/roof_stiffeners``).
    They bill as sheet goods, so no other table here names them."""
    counts: dict[tuple, int] = {}
    for roof in model.roofs:
        rafters = {m.child_key: m.profile for m in roof.members}
        for member in roof.members:
            if member.category != "bearing_stiffener":
                continue
            end, _, kind = (member.connection or ":").partition(":")
            rafter = rafters.get(member.child_key.removesuffix(f"-{end}-stiffener"))
            material = model.plan.library.material(member.material or "")
            key = (roof_name(model, roof.tag), _sentence(end),
                   member_words(rafter) if rafter else "—",
                   member_words(member.profile.removesuffix(" panel").removesuffix(" stiffener")),
                   getattr(material, "name", None) or "—",
                   _sentence(kind.removesuffix("-web-stiffener").replace("-", " ")))
            counts[key] = counts.get(key, 0) + 1
    return ScheduleTable("I-JOIST BEARING STIFFENERS (PAIRS)",
                         ("ROOF", "END", "RAFTER", "EACH PIECE", "MATERIAL", "CUT", "QTY"),
                         tuple((*key, f"{n:,}") for key, n in sorted(counts.items())))
