"""Structural screws holding furring/battens through continuous exterior insulation.

Walls and the roof are billed as two separate line items on purpose: they share the same
16 in x 24 in fastener grid, but a roof carries far more exterior foam, so its screws are a
different (longer) part. Both counts come from the resolved assembly stack, never a wall type.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

from typehaus.hardware.catalog import (
    ROLE_EXPOSED_FASTENER_PANEL_SCREW,
    ROLE_EXTERIOR_INSULATION_SCREW,
    ROLE_SIDELAP_STITCH_SCREW,
    hardware_for_role,
    screw_for_required_length,
)
from typehaus.hardware.config import (
    ExposedFastenerCladdingRules,
    ExteriorInsulationFastenerRules,
)
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.girt_sill_course import sill_block_screws
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.truss_girts import INNER
from typehaus.resolve.framing.truss_wall import (
    BLOCK_SPACING,
    girt_block_tier,
    truss_kind,
    truss_layer_name,
)
from typehaus.resolve.geometry import length, sub
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.model_wall_skin import skin_of
from typehaus.takeoff.hardware_row import hardware_row
from typehaus.takeoff.panel_fasteners import girt_pitch_in

# Float slack when a run divides evenly into its spacing (an 18 ft wall at 16 in o.c.).
_GRID_EPSILON = 1e-9

# Layers a screw passes through without anything of it bearing on them, so they never break
# the contact between a screwed strip/deck and the foam it is held off the framing by.
_MEMBRANE_FUNCTIONS = frozenset({"membrane"})

#: Screws per truss-wall block. Two, so the block cannot rotate about a single fastener —
#: which is the whole reason the block is 3-1/2" wide and slid flush to the OUTRIGGER's face
#: rather than centred on it: the outrigger is on the stud line, so that face is the stud's
#: face too, and both screws land inside the 1-1/2" the block laps the stud by.
TRUSS_BLOCK_SCREWS = 2

#: Screws per catlin-truss block. ONE, and that is a design decision rather than an
#: economy: the block cannot rotate because the girt lying across it is continuous and
#: screwed at every block along its run, so a second screw would be resisting a rotation
#: the course itself already prevents. Every screw here is wood-to-wood with continuous
#: lateral support — girt → block → sheathing → stud on the one-tier wall, and on the
#: two-tier one girt → block → sheathing → stud or girt → block → girt — and nothing
#: bears on foam.
#:
#: On the one-tier wall this is also the wall's ONLY fastener into the structure, which is
#: why the count matters more than the length: the block bears the cladding's gravity in
#: direct compression, so the screw is a pure withdrawal element and the schedule is the
#: one thing this wall cannot get wrong.
GIRT_BLOCK_SCREWS = 1

#: A girt's own thickness through the wall: the head-side stock every block screw crosses
#: before it reaches the block. 1-1/2", because a girt is a 2x4 laid flat and that never
#: varies here — but named rather than repeated, because it is one of three terms that add
#: up to the screw length and the other two are read off the model.
GIRT_STOCK_M = 1.5 * M_PER_IN


@dataclass(frozen=True)
class ExteriorInsulationFastening:
    """The screwed-strip condition found in one assembly's layer stack."""

    fastened_layer: str          # the furring/batten layer the screw head bears on
    through_thickness_m: float   # everything the screw passes through before the framing
    insulation_thickness_m: float

    def required_screw_length_in(self, rules: ExteriorInsulationFastenerRules) -> float:
        return (self.through_thickness_m / M_PER_IN) + rules.minimum_structural_embedment_in


def exterior_insulation_fastening(
    layer_stack: list, rules: ExteriorInsulationFastenerRules,
) -> ExteriorInsulationFastening | None:
    """Find the screwed furring condition in an interior→exterior ``(function, thickness_m,
    name)`` stack, or ``None`` when the assembly has none.

    A strip only takes *structural* screws when continuous insulation holds it off the
    framing; a rainscreen batten straight over sheathing takes ordinary siding nails and is
    deliberately not billed here.
    """
    structure_indices = [index for index, (function, _, _) in enumerate(layer_stack)
                         if function in rules.structure_layer_functions]
    if not structure_indices:
        return None
    structure_index = structure_indices[-1]  # outermost structural layer carries the screw
    outboard = list(enumerate(layer_stack))[structure_index + 1:]
    # A layer is only *the screwed one* when it bears on the foam: a wall's furring and a
    # vented roof's battens sit straight on the insulation, and a nailbase roof's top deck
    # does too. A ventilated mat rolled OVER that top deck does not — the mat is held by the
    # cladding's own clips, and the long screws already stopped at the deck beneath it. So
    # the screwed layer is the outermost candidate whose path back to the outermost
    # insulation crosses nothing but membranes.
    insulation_indices = [index for index, (function, _, _) in outboard
                          if function in rules.insulation_layer_functions]
    if not insulation_indices:
        return None
    insulation_index = insulation_indices[-1]
    fastened_index = next(
        (index for index, (function, _, _) in reversed(outboard)
         if function in rules.fastened_layer_functions and index > insulation_index
         and all(between_function in _MEMBRANE_FUNCTIONS
                 for between_function, _, _ in layer_stack[insulation_index + 1:index])),
        None,
    )
    if fastened_index is None:
        return None
    between = layer_stack[structure_index + 1:fastened_index + 1]
    insulation_m = sum(thickness for function, thickness, _ in between
                       if function in rules.insulation_layer_functions)
    if insulation_m <= 0.0:
        return None
    return ExteriorInsulationFastening(
        fastened_layer=layer_stack[fastened_index][2],
        through_thickness_m=sum(thickness for _, thickness, _ in between),
        insulation_thickness_m=insulation_m,
    )


def fastener_grid_count(run_m: float, rise_m: float, strip_spacing_m: float,
                        pitch_m: float) -> int:
    """Screws on a rectangular field: strips at ``strip_spacing_m`` o.c. across ``run_m``,
    fasteners at ``pitch_m`` along each strip up ``rise_m``. Both ends of both axes are
    fastened, hence the ``+ 1`` on each — a 16 ft wall at 16 in o.c. carries 13 strips."""
    if run_m <= 0.0 or rise_m <= 0.0:
        return 0
    strips = int(math.floor(run_m / strip_spacing_m + _GRID_EPSILON)) + 1
    per_strip = int(math.floor(rise_m / pitch_m + _GRID_EPSILON)) + 1
    return strips * per_strip


def _wall_layer_stack(wall, library) -> list:
    """Interior→exterior ``(function, thickness_m, name)`` of a wall's real depth layers
    (no cavity fill). Foam bonded to its panel at the factory counts as sheathing."""
    def bonded(ref: str) -> bool:
        return getattr(library.material(ref), "bonded_to_sheathing", False)
    return [("sheathing" if bonded(ly.material_ref) else ly.function, ly.thickness_m, ly.name)
            for ly in wall.depth_layers()]


def _wall_height_m(wall) -> float:
    """Cladding/furring height: exterior walls span floor-to-floor, and a raked top wall
    averages its two end elevations (the strips run the full raked face)."""
    top = ((wall.top_z0_m or wall.z1_m) + (wall.top_z1_m or wall.z1_m)) / 2.0
    return top - wall.z0_m


def _fields(model, wall, layer_name: str) -> list[tuple[float, float]]:
    """``(run, mean rise)`` of a layer: the wall's face, then its skin over a truss (#184)."""
    return [(length(sub(wall.axis[1], wall.axis[0])), _wall_height_m(wall)),
            *((ext.run_m, ext.area_m2 / ext.run_m) for ext in skin_of(model, wall)
              if ext.layer_name == layer_name)]


def exterior_insulation_screw_rows(model: ResolvedModel,
                                   rules: ExteriorInsulationFastenerRules) -> list:
    """Wall-furring and roof-batten screw lines, one row per (scope, screw length).

    Openings are not deducted: the strips do stop at a rough opening, but the added jamb,
    head, and sill furring around it takes those fasteners back, so the gross grid is the
    estimate a framer orders against.
    """
    strip_spacing_m = rules.strip_spacing_in * M_PER_IN
    pitch_m = rules.fastener_pitch_along_strip_in * M_PER_IN

    Group = dict
    groups: dict = {}

    def add(scope: str, storey: str, fastening: ExteriorInsulationFastening,
            count: int) -> None:
        if count <= 0:
            return
        required_in = fastening.required_screw_length_in(rules)
        item, length_in, part_number = screw_for_required_length(
            ROLE_EXTERIOR_INSULATION_SCREW, required_in, plan=model.plan)
        key = (scope, part_number)
        group: Group = groups.setdefault(key, {
            "item": item, "length_in": length_in, "part_number": part_number,
            "count": 0, "by_storey": Counter(), "required_in": required_in,
            "fastening": fastening,
        })
        group["count"] += count
        group["by_storey"][storey] += count
        # The governing (thickest) condition sets the screw length for the whole line.
        if required_in > group["required_in"]:
            group["required_in"], group["fastening"] = required_in, fastening

    for wall in model.walls:
        # A TRUSS WALL has no screwed-strip condition: its stack reads sheathing -> foam ->
        # furring as a rigid-CI wall's does, but only its BLOCKS are fastened back to the
        # framing, with no foam in the path (it is sprayed in afterwards). Those screws are
        # billed off the blocks themselves, below.
        if truss_layer_name(model.plan, wall.assembly) is not None:
            continue
        stack = _wall_layer_stack(wall, model.plan.library)
        fastening = exterior_insulation_fastening(stack, rules)
        if fastening is None:
            continue
        add("exterior wall furring", wall.storey, fastening,
            sum(fastener_grid_count(run_m, rise_m, strip_spacing_m, pitch_m)
                for run_m, rise_m in _fields(model, wall, fastening.fastened_layer)))

    for roof in model.roofs:
        assembly = model.plan.library.resolve_assembly(roof.assembly)
        if assembly is None:
            continue
        stack = [(layer.function.value, layer.thickness.meters, layer.name)
                 for layer in assembly.layers]
        fastening = exterior_insulation_fastening(stack, rules)
        if fastening is None:
            continue
        # A roof plane is billed by grid density: the resolved roof carries its true sloped
        # surface area, but not a per-plane run/rise to walk a grid across.
        cell_m2 = strip_spacing_m * pitch_m
        add("roof top deck", roof.storey, fastening,
            int(math.ceil(roof.surface_area_m2 / cell_m2)))

    from typehaus.takeoff.eave_fasteners import eave_screw_rows
    from typehaus.takeoff.girt_sill_fasteners import girt_sill_screw_rows

    rows = [*truss_wall_block_screw_rows(model, rules), *eave_screw_rows(model, rules),
            *girt_sill_screw_rows(model)]
    for (scope, part_number), group in sorted(groups.items()):
        fastening = group["fastening"]
        rows.append(hardware_row(
            group["item"], scope=scope, count=int(group["count"]), part_number=part_number,
            size=f"{group['length_in']:g} in",
            by_storey=dict(sorted(group["by_storey"].items())),
            basis=(f"{rules.strip_spacing_in:g} in o.c. strips x "
                   f"{rules.fastener_pitch_along_strip_in:g} in o.c. fasteners through "
                   f"{fastening.insulation_thickness_m / M_PER_IN:.2f} in exterior insulation "
                   f"({fastening.through_thickness_m / M_PER_IN:.2f} in total penetration + "
                   f"{rules.minimum_structural_embedment_in:g} in embedment = "
                   f"{group['required_in']:.2f} in required)"),
        ))
    return rows


def truss_wall_block_screw_rows(model: ResolvedModel,
                                rules: ExteriorInsulationFastenerRules) -> list:
    """The structural screws holding a truss wall's blocks back to what carries them.

    Counted off the resolved blocks rather than off a grid, because the blocks ARE the grid.
    A rigid-CI wall's 16 x 24 x one-screw schedule is the wrong shape *and* the wrong count
    for either truss, which is why this does not go through :func:`fastener_grid_count`.

    **Two walls, and on the girt wall it turns on how many tiers there are.** A Swinburne
    wall (``truss_frame.py``) puts a block every 40" up every outrigger on the 16" stud
    module and takes two screws through block + sheathing into the stud.

    A ONE-TIER catlin wall (``truss_girts.py``) puts a block on every other stud under every
    24" girt course and takes ONE screw per block, and that screw is the entire load path:
    8" through the girt (1-1/2"), the three-ply block (4-1/2") and the sheathing (1/2"),
    leaving 1-1/2" in the stud. One row, one length, no second pass.

    A TWO-TIER wall is still framed if an assembly asks for it: the two tiers land in
    different things, so they are two rows and two lengths — block-1 through girt + block +
    sheathing into the stud, block-2 through girt + block into the inner girt.

    Length is derived the same way every other screw here is: everything the screw passes
    through, plus the embedment rule. **No foam is in the path in any case** — every screw
    is wood-to-wood with continuous lateral support, and the ccSPF is sprayed around it
    afterwards.
    """
    from typehaus.resolve.framing.truss_wall import BLOCK_CATEGORY, truss_girt_bands

    groups: dict = {}
    for wall in model.walls:
        kind = truss_kind(model.plan, wall.assembly)
        if kind is None:
            continue
        sheathing_m = sum(layer.thickness_m for layer in wall.depth_layers()
                          if layer.function == "sheathing")
        bands = truss_girt_bands(model.plan, wall.assembly)
        one_tier = bands is not None and bands[0] is None
        for member in wall.members:
            if member.category != BLOCK_CATEGORY or sill_block_screws(member) is not None:
                continue  # a door sill course's blocks: takeoff/girt_sill_fasteners.py
            # The block's own depth through the wall, ply count included: a three-ply
            # ``3-2x4`` reads 4-1/2" here, which is exactly what the screw crosses.
            block_m = cross_section(member.profile).width_m
            if kind == "girt":
                tier = girt_block_tier(member.child_key)
                if tier is None:
                    continue
                # The screw's head bears on the GIRT — always one 1-1/2" stick — and its
                # point lands in the stud, so what it passes through is the girt, the block,
                # and then the sheathing for every block that sits ON the sheathing: the
                # inner tier of a two-tier wall, and the sole tier of a one-tier one.
                on_sheathing = one_tier or tier == INNER
                through_in = (GIRT_STOCK_M + block_m
                              + (sheathing_m if on_sheathing else 0.0)) / M_PER_IN
                scope = ("girt wall blocks" if one_tier
                         else f"girt wall block-{tier}")
                screws = GIRT_BLOCK_SCREWS
            else:
                through_in = (block_m + sheathing_m) / M_PER_IN
                scope, screws = "truss wall blocks", TRUSS_BLOCK_SCREWS
            required_in = through_in + rules.minimum_structural_embedment_in
            authored = (bands[1].framing if kind == "girt" and bands is not None
                        else None)
            clamped_in = (GIRT_STOCK_M + block_m) / M_PER_IN
            item, length_in, part_number, thread_in = _block_screw_choice(
                authored, required_in, clamped_in, model.plan)
            group = groups.setdefault((scope, part_number, round(required_in, 3)), {
                "item": item, "length_in": length_in, "part_number": part_number,
                "count": 0, "by_storey": Counter(), "required_in": required_in,
                "through_in": through_in, "scope": scope, "kind": kind,
                "tier": tier if kind == "girt" else None,
                "one_tier": kind == "girt" and one_tier,
                "block_in": block_m / M_PER_IN,
                "thread_in": thread_in, "clamped_in": clamped_in,
                "spacing_in": (2.0 if one_tier else 1.0) * rules.strip_spacing_in,
            })
            group["count"] += screws
            group["by_storey"][wall.storey] += screws

    return [hardware_row(
        group["item"], scope=group["scope"], count=int(group["count"]),
        part_number=group["part_number"], size=f"{group['length_in']:g} in",
        by_storey=dict(sorted(group["by_storey"].items())),
        basis=_block_screw_basis(group, rules),
    ) for _key, group in sorted(groups.items())]


def _block_screw_choice(framing, required_in: float, clamped_in: float,
                        plan=None) -> tuple:
    """The screw this row bills: the one the house AUTHORED, else the derived ladder.

    Returns ``(item, length_in, part_number, thread_in)``.

    An authored ``standoff_fastener_part`` is the screw
    ``checks/structural/girt_fastening.py`` graded, so the takeoff bills exactly it: ordering
    another would put the two in silent disagreement. The derived ladder stays for every
    wall that authors nothing, and is unchanged.

    Both paths are held to the THREAD ENGAGEMENT rule: plain shank must span the clamped
    stack (girt + block). The sheathing is nailed to the stud and is not being drawn
    together, so it is not in ``clamped_in``. A screw that fails it is refused outright,
    the same way an under-length one is: thread standing in the clamped members jacks them
    apart, and a row billing such a screw is worse than no row.
    """
    from typehaus.hardware.catalog import screw_by_part_number
    part = getattr(framing, "standoff_fastener_part", None) if framing is not None else None
    if part is None:
        item, length_in, part_number = screw_for_required_length(
            ROLE_EXTERIOR_INSULATION_SCREW, required_in, plan=plan)
        thread_in = item.thread_length_in_by_length_in.get(length_in)
    else:
        item, length_in, thread_in = screw_by_part_number(part, plan)
        part_number = part
        if length_in + 1e-9 < required_in:
            raise LookupError(
                f"authored girt screw {part} is {length_in:g} in and the crossing needs "
                f"{required_in:.2f} in")
    if thread_in is not None and length_in - thread_in + 1e-9 < clamped_in:
        raise LookupError(
            f"girt screw {part_number} threads {thread_in:g} in of its {length_in:g} in, "
            f"leaving {length_in - thread_in:g} in of plain shank for a {clamped_in:.2f} in "
            f"clamped stack — the thread would stand in the members it has to clamp")
    return item, length_in, part_number, thread_in


def _block_screw_basis(group: dict, rules: ExteriorInsulationFastenerRules) -> str:
    """The honest sentence behind one block-screw row: what it goes through, and why that many.

    Two different fastening stories share this function because they share the row shape,
    and an estimator reading either one has to be able to re-derive the count from the
    model without opening it.
    """
    penetration = (f"({group['through_in']:.2f} in through + "
                   f"{rules.minimum_structural_embedment_in:g} in embedment = "
                   f"{group['required_in']:.2f} in required)")
    if group["kind"] != "girt":
        return (f"{TRUSS_BLOCK_SCREWS} per block; one block at each end of every outrigger "
                f"run and the rest spread at max {BLOCK_SPACING.inches:g} in o.c., "
                f"outriggers at {rules.strip_spacing_in:g} in o.c. "
                f"{penetration.replace('in through', 'in through block + sheathing')}")
    if group["one_tier"]:
        # The single load path, and the sentence an estimator has to be able to re-derive:
        # count the blocks, buy that many 8" screws, and there is no second fastener anywhere
        # in this wall.
        thread = ""
        if group.get("thread_in") is not None:
            # The number that decides whether this screw works at all, and the one the old
            # SDWS row never said: plain shank has to span the clamped stack.
            thread = (f", {group['thread_in']:g} in thread, all of it past the block "
                      f"({group['clamped_in']:.2f} in clamped stack spanned by "
                      f"{group['length_in'] - group['thread_in']:g} in of plain shank)")
        return (f"{GIRT_BLOCK_SCREWS} per block into the stud, on its centerline, not the block's, "
                f"through girt (1.5 in) + block ({group['block_in']:.2f} in, 3 plies) + "
                f"sheathing{thread}; one block under every girt course on every other stud "
                f"({group['spacing_in']:g} in o.c.) plus one at each free course end, and "
                f"one under every jamb post and head/sill course {penetration}")
    lands = ("the stud, through girt + block + sheathing" if group["tier"] == INNER
             else "the inner girt, through girt + block")
    offset = ("on the stud line" if group["tier"] == INNER
              else f"mid-bay, {rules.strip_spacing_in / 2:g} in off the block-1 line")
    return (f"{GIRT_BLOCK_SCREWS} per block into {lands}; one block under every girt course "
            f"at each stud station ({rules.strip_spacing_in:g} in o.c., {offset}) plus one "
            f"at each free course end {penetration}")


def _exposed_fastener_cladding_layer(model: ResolvedModel, wall):
    """The wall's outermost CLADDING layer, if its material is face-fastened.

    The gate is ``Material.exposed_fastener`` and nothing else — not the tag, not the
    finish. A clipped or seamed panel's fixings are already inside its $/SF cladding rate,
    so a wall that does not opt in must bill NOTHING here or the screws are billed twice.
    """
    cladding = [layer for layer in wall.depth_layers() if layer.function == "cladding"]
    if not cladding:
        return None
    outermost = cladding[-1]
    material = model.plan.library.material(outermost.material_ref)
    if material is None or not material.exposed_fastener:
        return None
    return outermost


def exposed_fastener_cladding_screw_rows(model: ResolvedModel,
                                         rules: ExposedFastenerCladdingRules) -> list:
    """Panel screws for face-fastened metal wall cladding, one row per screw length.

    Two terms, because they answer to different geometry:

    *Field* — one screw per flat between major ribs at every support crossing: the grid
    :func:`fastener_grid_count` walks, rib pitch across the run, girt pitch up the rise.

    *Sidelap* — a stitch line down each panel-to-panel joint, at one joint per panel
    coverage width, spaced along its height. The field grid cannot produce these: a sidelap
    is not a support, so no support crossing lands on it. It bills a different part — a
    self-drilling lap screw, metal to metal — because there is no wood behind a sidelap.

    Openings are not deducted, as in :func:`exterior_insulation_screw_rows`: trim, closures
    and jamb returns take those screws back, so a crew orders the gross count.
    """
    rib_pitch_m = rules.rib_pitch_in * M_PER_IN
    coverage_m = rules.panel_coverage_in * M_PER_IN
    stitch_pitch_m = rules.sidelap_stitch_pitch_in * M_PER_IN

    required_in = rules.panel_thickness_in + rules.support_embedment_in
    item, length_in, part_number = screw_for_required_length(
        ROLE_EXPOSED_FASTENER_PANEL_SCREW, required_in, plan=model.plan)
    stitch = hardware_for_role(ROLE_SIDELAP_STITCH_SCREW, plan=model.plan)

    field_by_storey: Counter = Counter()
    sidelap_by_storey: Counter = Counter()
    pitches: set[float] = set()
    for wall in model.walls:
        layer = _exposed_fastener_cladding_layer(model, wall)
        pitch_in = girt_pitch_in(model, getattr(wall, "assembly", None), rules.support_pitch_in)
        for run_m, rise_m in _fields(model, wall, layer.name) if layer is not None else ():
            if run_m <= 0.0 or rise_m <= 0.0:
                continue
            field_by_storey[wall.storey] += fastener_grid_count(
                run_m, rise_m, rib_pitch_m, pitch_in * M_PER_IN)
            pitches.add(pitch_in)
            # Joints, not panels: N panels lap at N-1 joints, and a run one coverage wide has
            # none. A partial last panel still makes a joint, hence ceil.
            joints = max(0, int(math.ceil(run_m / coverage_m - _GRID_EPSILON)) - 1)
            per_joint = int(math.floor(rise_m / stitch_pitch_m + _GRID_EPSILON)) + 1
            sidelap_by_storey[wall.storey] += joints * per_joint
    embedment = (f"{rules.panel_thickness_in:g} in panel + "
                 f"{rules.support_embedment_in:g} in support embedment = "
                 f"{required_in:.2f} in required")
    rows = []
    for scope, by_storey, basis, part, part_no, size in (
        ("exposed-fastener panel field", field_by_storey,
         f"{rules.rib_pitch_in:g} in o.c. flats between major ribs x "
         f"{' / '.join(f'{p:g}' for p in sorted(pitches))} in o.c. supports, openings not "
         f"deducted ({embedment})", item, part_number, f"{length_in:g} in"),
        ("exposed-fastener panel sidelap", sidelap_by_storey,
         f"one stitch line per {rules.panel_coverage_in:g} in panel coverage at "
         f"{rules.sidelap_stitch_pitch_in:g} in o.c., metal to metal through the lap",
         stitch, None, "7/8 in"),
    ):
        count = sum(by_storey.values())
        if count <= 0:
            continue
        rows.append(hardware_row(
            part, scope=scope, count=int(count), part_number=part_no, size=size,
            by_storey=dict(sorted(by_storey.items())), basis=basis,
        ))
    return rows
