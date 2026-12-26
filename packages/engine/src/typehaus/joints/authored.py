"""The authored-connector guard: what the plan has already made by hand.

Every derivation in this package asks this first. An authored ``Connector`` is the plan
stating that a joint is made, and a rule that billed one anyway would be the same
double-billing error ``Material.exposed_fastener`` exists to prevent — the sunken garden
and the breezeway author twenty connectors between them.

Two grains, and the difference is load-bearing. :func:`tags_covered_by` asks "is this
element mentioned at all", which is the right question for a post base (a post has exactly
one) and the wrong one for a beam/post joint: a post carries several beams and they are not
all strapped. :func:`authored_joints` is the pairwise answer, and a support stands a rule
down only when one connector names the support and the thing bearing on it *together*.
"""

from __future__ import annotations

import math

from typehaus.model.enums import ConnectorKind
from typehaus.model.structure import Connector
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

#: The part number of a joint no catalog part fits (``_no_part``). The checks FAIL it.
NO_PART = "NO PART FOR "


def authored_connectors(model: ResolvedModel) -> list:
    """Every authored ``Connector`` in the plan."""
    return [element for storey in model.plan.storeys
            for element in model.plan.storey_elements(storey.tag)
            if isinstance(element, Connector)]


def tags_covered_by(model: ResolvedModel, kinds: frozenset) -> set:
    """Every element tag an authored connector of one of ``kinds`` already names.

    Tag-based rather than geometric on purpose: ``Connector.connects`` is the plan's own
    statement of which members the hardware joins, it is what
    ``emit/draw/roofframingplan.py`` reads for the tie schedule, and it survives a member
    being re-resolved at a slightly different coordinate.
    """
    covered: set = set()
    for element in authored_connectors(model):
        if element.kind in kinds:
            covered.update(element.connects)
    return covered



def _cast_in(size: str | None, plan) -> bool:
    """A cast-in base (``StructuralHardware.anchorage_in_rating``) brings its own anchorage."""
    from typehaus.hardware.catalog import hardware_by_model

    item = hardware_by_model(size or "", plan) if size else None
    return bool(getattr(item, "anchorage_in_rating", False))


def cast_in_post_tags(model: ResolvedModel) -> set:
    """Tags named by an authored POST_BASE that is itself cast in: it buys no separate bolt,
    and unlike ``anchored=False`` it still develops uplift (through its own rating)."""
    return {tag for element in authored_connectors(model)
            if element.kind is ConnectorKind.POST_BASE and _cast_in(element.size, model.plan)
            for tag in element.connects}


def unanchored_post_tags(model: ResolvedModel) -> set:
    """Tags named by an authored POST_BASE that declares ``anchored=False``.

    A bearing-only base takes no cast-in bolt, so :func:`post_base_anchor_rows` must not
    bill one. See ``Connector.anchored`` for what the plan is claiming when it sets this.
    """
    unanchored: set = set()
    for element in authored_connectors(model):
        if element.kind is ConnectorKind.POST_BASE and not getattr(element, "anchored", True):
            unanchored.update(element.connects)
    return unanchored


def authored_joints(model: ResolvedModel, kinds: frozenset) -> set:
    """Every PAIR of tags one authored connector of ``kinds`` names together.

    The coarser :func:`tags_covered_by` answers "is this element mentioned at all", which is
    the right question for a post base (a post has exactly one) and the wrong one for a
    beam/post joint (a post carries several beams, and they are not all strapped).
    """
    joints: set = set()
    for element in authored_connectors(model):
        if element.kind not in kinds:
            continue
        tags = list(element.connects)
        for index, left in enumerate(tags):
            for right in tags[index + 1:]:
                joints.add(frozenset({left, right}))
    return joints


def hanger_specs(model: ResolvedModel) -> dict[tuple[str, str], str]:
    """Authored part per ``(carrier tag, floor tag)`` — see ``Connector.hanger_spec_pair``."""
    specs: dict[tuple[str, str], str] = {}
    for element in authored_connectors(model):
        pair = element.hanger_spec_pair(model.plan)
        if pair is not None and element.size:
            specs[pair] = element.size
    return specs


def hanger_part(connection, specs: dict[tuple[str, str], str], plan=None):
    """``(role, catalog item, part number)`` for one hung end.

    An authored spec for its (carrier, floor) wins and bills under its own catalog role.
    Otherwise the derived family: LUC for landing framing, LSCZ for a stair stringer, LSSR
    sloped, IUS/THA for an I-joist/floor-truss end, LUS/LUSZ level by the carrier's treatment.
    """
    from typehaus.hardware.catalog import (
        EXPOSURE_DRY,
        EXPOSURE_TREATED,
        ROLE_CONCEALED_FLANGE_HANGER,
        ROLE_FACE_MOUNT_JOIST_HANGER,
        ROLE_FLOOR_TRUSS_HANGER,
        ROLE_IJOIST_FACE_MOUNT_HANGER,
        ROLE_LANDING_EDGE_ANGLE,
        ROLE_SCL_FACE_MOUNT_HANGER,
        ROLE_SLOPED_JOIST_HANGER,
        ROLE_STAIR_STRINGER_CONNECTOR,
        hardware_by_model,
        hardware_for_role,
        role_items,
        sized_hanger_model,
        structural_hardware_catalog,
    )
    from typehaus.resolve.framing.profiles import cross_section

    authored = specs.get((connection.carrier_tag, connection.member_floor))
    if authored is not None and not connection.sloped:
        item = authored_hanger_item(authored, connection.member_profile, plan)
        if item is None:
            raise LookupError(f"authored hanger {authored!r} on {connection.carrier_tag} x "
                              f"{connection.member_floor} is not in the hardware catalog")
        swapped = item is not hardware_by_model(authored, plan)
        return item.role, item, item.model if swapped else authored
    on_rim = (connection.carrier_category == "landing_framing"
              and connection.member_category == "landing_framing")
    if on_rim and connection.seat_z_m < connection.carrier_soffit_m - M_PER_IN / 8:
        item = hardware_for_role(ROLE_LANDING_EDGE_ANGLE, plan=plan)
        return ROLE_LANDING_EDGE_ANGLE, item, item.model
    if on_rim or connection.carrier_category == "column":
        # A post face or a rim's end is no wider than the hanger's flanges: the concealed part.
        item, part = _sized_in_role(ROLE_CONCEALED_FLANGE_HANGER, connection.member_profile,
                                    plan=plan)
        return ROLE_CONCEALED_FLANGE_HANGER, item, part
    if connection.member_category == "stringer":
        item = hardware_for_role(ROLE_STAIR_STRINGER_CONNECTOR, plan=plan)
        return ROLE_STAIR_STRINGER_CONNECTOR, item, item.model
    if connection.sloped:
        item, part = _sized_in_role(ROLE_SLOPED_JOIST_HANGER, connection.member_profile, "LSSR",
                                    plan=plan)
        if item.model.startswith("LRU") and not _lru_takes(connection):
            item, part = _sized_in_role(ROLE_SLOPED_JOIST_HANGER, "", "LSSR", plan=plan)
        return ROLE_SLOPED_JOIST_HANGER, item, part
    exposure = EXPOSURE_TREATED if connection.carrier_treated else EXPOSURE_DRY
    # A multi-ply LVL (a floor-opening header) takes the part catalogued for its profile.
    def serves(item):
        return (connection.member_profile in item.fits_nominal
                and item.exposure in (None, exposure))

    scl = next((i for i in role_items(ROLE_SCL_FACE_MOUNT_HANGER, plan) if serves(i)), None)
    if scl is None and any(serves(i) for i in structural_hardware_catalog()
                           if i.role == ROLE_SCL_FACE_MOUNT_HANGER):
        _refuse_pick(ROLE_SCL_FACE_MOUNT_HANGER, connection.member_profile)
    if scl is not None:
        return ROLE_SCL_FACE_MOUNT_HANGER, scl, scl.model
    # An I-joist or open-web truss end takes its own family, never the sawn-lumber LUS: the
    # row catalogued for its series and depth, else the bare family (no flange invented).
    shape = cross_section(connection.member_profile.split(":")[0]).shape
    if shape == "i_joist":
        item, part = _sized_in_role(ROLE_IJOIST_FACE_MOUNT_HANGER, connection.member_profile,
                                    plan=plan)
        return ROLE_IJOIST_FACE_MOUNT_HANGER, item, part
    if shape == "floor_truss":
        item = hardware_for_role(ROLE_FLOOR_TRUSS_HANGER, plan=plan)
        return ROLE_FLOOR_TRUSS_HANGER, item, item.model
    item = hardware_for_role(ROLE_FACE_MOUNT_JOIST_HANGER, exposure=exposure, plan=plan)
    return (ROLE_FACE_MOUNT_JOIST_HANGER, item,
            sized_hanger_model(item, connection.member_profile))


def _lru_takes(connection) -> bool:
    """The slope is in the LRUZ's range and its 3" face nails stop inside the carrier. Its other
    nailing, for a single 2x carrier at 0.81 of the load, is not carried here."""
    from typehaus.hardware.hanger_dimensions import LRU_MIN_CARRIER_IN, LRU_SLOPE_DEG

    low, high = LRU_SLOPE_DEG
    return (low - 1e-6 <= math.degrees(connection.slope_radians) <= high + 1e-6
            and connection.carrier_width_m / M_PER_IN >= LRU_MIN_CARRIER_IN - 1e-6)


def _sized_in_role(role: str, profile: str, family: str | None = None, *, plan=None):
    """``(item, part)``: the ``role`` row whose ``fits_nominal`` names this member (series
    and depth), else the role's unsized record under its family name — never a guess. A
    house's own unsized part keeps its own model."""
    from typehaus.hardware.catalog import is_shared_part, role_items, structural_hardware_catalog

    nominal = profile.split(":")[0].strip()
    items = role_items(role, plan)
    sized = next((item for item in items if nominal in item.fits_nominal), None)
    if sized is not None:
        return sized, sized.model
    every = [item for item in structural_hardware_catalog() if item.role == role]
    generic = next((item for item in items if not item.fits_nominal), None)
    if len(items) < len(every) and generic is None:
        _refuse_pick(role, profile)
    if generic is None and family is None:
        generic = _no_part(role, nominal)
    generic = generic or items[0]  # a named family: its first row stands for it
    return generic, (family if family and is_shared_part(generic) else generic.model)


def _no_part(role: str, nominal: str):
    """The stand-in for a role with no part for ``nominal``: it says so on the bill and in the
    checks, and orders nothing. A raise here would stop the whole house from resolving."""
    from typehaus.hardware.catalog import StructuralHardware

    what = role.replace("_", " ")
    return StructuralHardware(
        tag=f"no-{role}", name=f"No {what} in the catalog fits a {nominal}", role=role,
        manufacturer="", model=f"{NO_PART}{nominal}", source="no catalog record")


def _refuse_pick(role: str, profile: str) -> None:
    raise LookupError(f"hardware_roles[{role!r}] picks no item that fits {profile}; add one "
                      "to the pick or remove the role")


def authored_hanger_item(authored: str, profile: str, plan=None):
    """The part an authored hanger spec puts on a member of ``profile``.

    The spec names the part for the field's own member. A line built up past it (a
    ``SuspensionAnchor``'s 3-ply) takes the part catalogued for its ply count in the same
    role and exposure, the house's own first where the spec is the house's; a spec whose part
    states no sizes covers every profile.
    """
    from typehaus.hardware.catalog import (
        hardware_by_model,
        hardware_capacity_records,
        house_hardware,
        structural_hardware_catalog,
    )

    item = hardware_by_model(authored, plan)
    nominal = profile.split(":")[0].strip()
    if item is None or not item.fits_nominal or nominal in item.fits_nominal:
        return item
    own = house_hardware(plan)
    return next((other for other in (*(own if item in own else ()),
                                     *structural_hardware_catalog(),
                                     *hardware_capacity_records())
                 if other.role == item.role and other.exposure == item.exposure
                 and nominal in other.fits_nominal), item)
