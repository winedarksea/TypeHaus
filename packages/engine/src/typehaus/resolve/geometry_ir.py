"""The derived-geometry IR: one description of what the building *is*, shaped for emitters.

Geometry math happens once, in ``resolve/``, and the emitters are serializers: IFC still
owns entity classes, psets and containment; glTF still owns buffers and materials; neither
owns the shape of a stud.

Both Python emitters read it today. Most three.js builders retain their own geometry;
opening products are served as their parts and extruded as served.
The broader viewer render path is staying
(→ ``ui/src/three/wholeHouseGlb.ts`` ``WHOLE_HOUSE_GLB_PRIMARY``),
so the vocabularies it shares with these — finish keys, layer visibility groups, the opening
product's constants — are pinned by parity tests rather than by deletion.

Conventions
-----------
* **Metres, plan frame**: x/y in plan, z up. glTF's ``(x, z, -y)`` swizzle is an emitter
  detail and does not appear here.
* **Orientation-neutral**: rings and corners are final 3D coordinates. No compass keys, no
  ``"x"``/``"y"`` ridge tokens — the producer *applies* roof edge setbacks and rake, so
  rotating a building later touches ``resolve/`` alone.
* **Stdlib only.** The whole engine runs in Pyodide in the browser, which is exactly how the
  in-browser viewer can emit its own GLB; a dependency here would break that.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

# A 2D plan-frame ring (x, y), and a true 3D ring — both closed implicitly (no repeated
# first point).
Vec2 = tuple[float, float]
Vec3 = tuple[float, float, float]
Ring = tuple[Vec2, ...]
Ring3 = tuple[Vec3, ...]


@dataclass(frozen=True)
class GPrism:
    """A plan ring extruded from ``z0_m`` to ``z1_m``.

    ``top`` gives per-vertex top elevations for a raked prism (a wall under a sloped
    ceiling, a floor deck following a ramp); ``None`` means a flat top at ``z1_m``. ``voids``
    are plan rings subtracted through the full height — the opening holes in a wall layer.
    """

    ring: Ring
    z0_m: float
    z1_m: float
    top: tuple[float, ...] | None = None
    voids: tuple[Ring, ...] = ()

    def __post_init__(self) -> None:
        if self.top is not None and len(self.top) != len(self.ring):
            raise ValueError(
                f"GPrism.top has {len(self.top)} elevations for {len(self.ring)} vertices"
            )


@dataclass(frozen=True)
class GBox:
    """An eight-corner hexahedron: matching bottom and top rings, vertex for vertex.

    Generalized from :class:`ResolvedSolarPanel`, which already carried exactly this pair.
    One shape covers three different needs — an upright member with an ``orient``ed section,
    a raked member whose ends sit at different elevations, and a tapered band that grows from
    heel to ridge — because all three are just different corners.
    """

    corners_bottom: Ring3
    corners_top: Ring3

    def __post_init__(self) -> None:
        if len(self.corners_bottom) != len(self.corners_top):
            raise ValueError("GBox rings must correspond vertex for vertex")
        if len(self.corners_bottom) < 3:
            raise ValueError("GBox needs at least three corners per ring")


@dataclass(frozen=True)
class GMesh:
    """Pre-tessellated geometry, for shapes no prism or box describes.

    Arch spandrels and curved soffits live here. ``normals`` are carried when they are
    *analytic* rather than facet-derived — an arch soffit reads as a smooth curve only if
    the normals come from the curve, not from the triangles approximating it. ``uvs`` are
    carried for the seam families (standing seam, lap siding) whose material needs to know
    where along the surface it is.
    """

    positions: tuple[Vec3, ...]
    triangles: tuple[tuple[int, int, int], ...]
    normals: tuple[Vec3, ...] | None = None
    uvs: tuple[tuple[float, float], ...] | None = None
    # Which vertices actually lie on the curved surface. A triangle claims analytic shading
    # only when *all* its corners do: the side and top facets of an arch head borrow corners
    # from the soffit curve but are themselves flat, and shading those as curved bends a flat
    # face. Empty means "nothing here is curved", so normals are advisory only.
    curved_vertices: frozenset[int] = frozenset()

    def __post_init__(self) -> None:
        count = len(self.positions)
        if self.normals is not None and len(self.normals) != count:
            raise ValueError("GMesh.normals must be per-position")
        if self.uvs is not None and len(self.uvs) != count:
            raise ValueError("GMesh.uvs must be per-position")
        if self.triangles and max(map(max, self.triangles)) >= count:
            tri = next(tri for tri in self.triangles if max(tri) >= count)
            raise ValueError(f"GMesh triangle {tri} indexes past {count} positions")


def signed_volume(positions, triangles) -> float:
    """Divergence-theorem volume of a closed triangle mesh: positive when wound outward."""
    total = 0.0
    for a, b, c in triangles:
        p, q, r = positions[a], positions[b], positions[c]
        total += (p[0] * (q[1] * r[2] - q[2] * r[1]) + p[1] * (q[2] * r[0] - q[0] * r[2])
                  + p[2] * (q[0] * r[1] - q[1] * r[0]))
    return total / 6.0


@dataclass(frozen=True)
class GSweep:
    """A planar profile swept along a vector — a member with a shape cut out of it.

    Exists for the birdsmouth. A notched rafter is not a box, and the alternatives were
    worse: a ``GMesh`` routes the hot path (15,160 member solids per resolve) through the
    fragile chaining branch, costs several times a box's allocation, loses IFC's swept-solid
    idiom and has no ``memberBox.ts`` counterpart.

    This *is* ``IfcExtrudedAreaSolid(IfcArbitraryClosedProfileDef)``, so IFC gets more
    idiomatic rather than less; glTF's ``add_sweep`` is ``add_gbox``'s shape; and in the
    slice kernel the common case — extruded perpendicular to the cut plane — makes the cut
    face the profile itself, projected.

    ``profile`` is closed implicitly and may be non-convex (the birdsmouth's reflex vertex is
    the whole point). ``extrude`` must not lie in the profile's plane.
    """

    profile: Ring3
    extrude: Vec3

    def __post_init__(self) -> None:
        if len(self.profile) < 3:
            raise ValueError("GSweep needs at least three profile points")
        if all(abs(component) < 1e-12 for component in self.extrude):
            raise ValueError("GSweep.extrude must not be the zero vector")


# Evaluated at import time (no ``from __future__`` deferral for a module-level alias), so
# the ``X | Y`` form has to be a real runtime union — which it is on the 3.11 floor.
GSolid = GPrism | GBox | GMesh | GSweep


def remap_plan(solid: GPrism | GBox | GMesh, to_plan) -> GPrism | GBox | GMesh:
    """``solid`` with every vertex's (x, y) sent through ``to_plan``; z is kept.

    One footprint remap for the three wall-layer shapes (a layer on a falling slab is a
    ``GBox``, ``resolve/layer_seat.py``). A GSweep is not one, and raises."""
    def pts(ring):
        return tuple((*to_plan(p), *p[2:]) for p in ring)
    if isinstance(solid, GPrism):
        return replace(solid, ring=tuple(to_plan(p) for p in solid.ring),
                       voids=tuple(tuple(to_plan(p) for p in r) for r in solid.voids))
    if isinstance(solid, GBox):
        return replace(solid, corners_bottom=pts(solid.corners_bottom),
                       corners_top=pts(solid.corners_top))
    if isinstance(solid, GMesh):
        return replace(solid, positions=pts(solid.positions))
    raise TypeError(f"remap_plan: no plan footprint for {type(solid).__name__}")


@dataclass(frozen=True)
class PartCatalogRef:
    """What the catalog called this part — the provenance ``material_key`` throws away.

    ``material_key`` is deliberately lossy: ``vocabulary/finishes.layer_material_key`` folds
    through ``family_of``, so polyiso, XPS and EPS all become ``"rigid"``. That is right for
    a viewer material and wrong for a detail, whose whole job is telling XPS from polyiso —
    ``palette.DETAIL_HATCH`` and ``Hatch.material`` both key on the *raw* ref.

    One nested record rather than five flat fields: ``GPart``'s constructor stays legible,
    and ``None`` states "no catalog provenance" once. The generic record stays in the IR;
    the authored-door serializer projects only the material fields its viewer needs.
    """

    material_ref: str | None = None   # "polyiso", "standing-seam"; None for plain lumber
    role: str | None = None           # a LayerFunction value, or FramedMember.category
    name: str | None = None           # "CI", "stud-007" — the layer ladder's label
    thickness_m: float | None = None  # layers only
    profile: str | None = None        # members only


@dataclass(frozen=True)
class GPart:
    """One addressable piece of an element: a layer band, a member, a leaf, a deck.

    The key is what the part *is* within its element (``"layer:gypsum"``, ``"member:stud-007"``,
    ``"leaf"``, ``"glass"``, ``"deck"``) and is stable across builds, so a viewer selection or
    an IFC GUID can hang off it.
    """

    key: str
    solids: tuple[GSolid, ...]
    # A semantic finish key from the shared vocabulary (`vocabulary/finishes.py`, mirrored in
    # `ui/src/three/finishKeys.ts`) — never an RGBA. Python maps it to a flat colour for
    # export; the viewer maps it to a procedural material.
    material_key: str
    # Which band of the assembly this part belongs to, from ALL_LAYER_VISIBILITY_GROUPS.
    # Per-layer visibility rides this.
    layer_group: str | None = None
    # ``"<ownerUid>::<childKey>"`` for framing, so a merged member mesh can resolve a pick
    # back to one stick.
    member_uid: str | None = None
    # What the catalog called this part, for consumers that need the raw ref rather than the
    # folded finish key. Trailing and defaulted: every ``GPart(...)`` in the tree is
    # keyword-only, so nothing downstream moves.
    catalog: PartCatalogRef | None = None


@dataclass(frozen=True)
class ElementGeometry:
    """Every solid one resolved element contributes, grouped into addressable parts."""

    uid: str
    kind: str
    #: The trade SET this element rides: a wall body is every trade its layers belong to, a
    #: solid is one. An element draws iff any of its trades is visible (→ ui tradeVisibility).
    trades: tuple[str, ...] = ()
    parts: tuple[GPart, ...] = ()

    @property
    def trade(self) -> str:
        """The primary trade — what the IFC emitter and the slicer key on."""
        return self.trades[0] if self.trades else "concrete"


@dataclass(frozen=True)
class GeometryModel:
    """The whole building's derived geometry."""

    elements: tuple[ElementGeometry, ...] = field(default_factory=tuple)

    def by_uid(self, uid: str) -> ElementGeometry | None:
        return self._uid_index().get(uid)

    def _uid_index(self) -> dict[str, ElementGeometry]:
        """Uid -> element, built once per instance and cached like ``PlanModel._tag_index``:
        keyed on the identity of ``self.elements`` so a ``dataclasses.replace()`` copy (this
        class is frozen) misses and rebuilds rather than inheriting a stale index. Both
        emitters called this once per element via a linear scan over the whole model."""
        cached = self.__dict__.get("_uid_index_cache")
        if cached is not None and cached[0] is self.elements:
            return cached[1]
        index = {el.uid: el for el in self.elements}
        object.__setattr__(self, "_uid_index_cache", (self.elements, index))
        return index

    def part(self, uid: str, key: str) -> GPart | None:
        """One named part of one element, or ``None`` if either is absent.

        Shared so a caller need not duplicate the "is there geometry at all" guard —
        ``resolve_preview`` skips the geometry stage on purpose, so a caller can hand an
        emitter a model with no IR.
        """
        element = self.by_uid(uid)
        if element is None:
            return None
        return next((part for part in element.parts if part.key == key), None)

    def of_kind(self, kind: str) -> tuple[ElementGeometry, ...]:
        return tuple(el for el in self.elements if el.kind == kind)
