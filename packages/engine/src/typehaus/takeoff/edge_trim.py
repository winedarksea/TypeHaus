"""Edge trim by the lineal foot — the fascia/soffit/flashing family the solids sweep hides.

Cubic feet of PVC and aluminium is not how a fascia board or a drip edge is bought.
``glazing_trim_takeoff`` bills its own extrusions the same lineal-foot way and
``drainage_takeoff`` covers the stormwater half (gutter, leader); this section is the rest
of the family: the boards and formed metal along a deck or roof edge.

Two sources, exactly like the gutters:

* **authored edge runs** — :class:`~typehaus.model.trim.Fascia`, ``EaveSoffit`` and
  ``Flashing`` elements, billed along the path they are authored on. (``Gutter`` and
  ``Downspout`` belong to ``drainage``; ``GlazingTrim`` to ``glazing_trim``.)
* **derived roof trim** — the fascia boards, soffit panels, formed corner/rake trim,
  drip-edge band, formed drip edge and vented ridge cap :mod:`typehaus.resolve.roof_trim`
  hangs off a resolved roof plane. The derived *gutter* members are deliberately absent
  here — ``drainage`` already bills them, and one channel must not appear on two orders.

Mirror flags, following ``wood_surfaces``' convention: an authored run also resolves as
solids (counted by ``structural_solids``) and a derived member is a ``FramedMember`` under
``all_members()`` (counted by ``framing``), so every row says which other section sees the
same material — the primary *lineal-foot* billing lives here either way.
"""

from __future__ import annotations

from typehaus.quantities import FT_PER_M, M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_shingle_ridge import SHINGLE_RIDGE_CONNECTIONS
from typehaus.takeoff.cladding_trim import catalog_roof_edge
from typehaus.takeoff.measures import path_length_m

#: Derived roof-trim member categories billed here by the foot. ``gutter`` is excluded on
#: purpose (``drainage`` bills it); everything else the roof derives along an edge is trim
#: somebody orders in sticks or brake-formed lengths.
_DERIVED_CATEGORIES = frozenset({"fascia", "soffit", "cladding", "corner_trim", "ridge_cap",
                                 "drip_edge", "ridge_closure"})

#: Banded derived categories resolve one run as several thin bands sharing a span; billing
#: every band would multiply the order. Per run, only the named band's length is counted —
#: the same dedupe ``takeoff/drainage.py::_add_derived_eave_gutters`` does with ``bottom``.
_BANDED_MEASURE = {"corner_trim": "face", "drip_edge": "face", "ridge_closure": "face"}

#: The order line a derived category bills under, where it is not its own name: the formed
#: drip edge is the same brake-formed piece an authored ``drip_flashing`` run is.
_BILLED_AS = {"cladding": "edge_cladding", "drip_edge": "drip_flashing"}


class _Rows:
    """Accumulator keyed on what makes two runs the same line on the order."""

    def __init__(self) -> None:
        self._rows: dict[tuple, dict[str, object]] = {}

    def add(self, category: str, profile: str, material: str, *, tag: str,
            length_m: float, mirror: str) -> None:
        key = (category, material, profile)
        row = self._rows.get(key)
        if row is None:
            row = self._rows[key] = {
                "category": category, "profile": profile, "material": material,
                "count": 0, "length_m": 0.0, "mirror": mirror, "tags": [],
            }
        row["count"] = int(row["count"]) + 1
        row["length_m"] = float(row["length_m"]) + length_m
        tags = row["tags"]
        assert isinstance(tags, list)
        tags.append(tag)

    def finish(self) -> list[dict[str, object]]:
        out: list[dict[str, object]] = []
        for key in sorted(self._rows, key=lambda k: tuple(map(str, k))):
            row = self._rows[key]
            out.append({
                "category": row["category"], "profile": row["profile"],
                "material": row["material"], "count": int(row["count"]),
                "length_ft": round(float(row["length_m"]) * FT_PER_M, 1),
                # Which other section sees the same material (→ module docstring): solids
                # for an authored run, the framing cut list for a derived member.
                "also_in_structural_solids": row["mirror"] == "structural_solids",
                "also_in_framing": row["mirror"] == "framing",
                "tags": sorted(row["tags"]),
            })
        return out


def _section_profile(depth_m: float, thickness_m: float) -> str:
    """The authored run's cross-section as an orderable name, face × thickness in inches."""
    return f'{depth_m / M_PER_IN:g}" x {thickness_m / M_PER_IN:g}"'


def edge_trim_runs(model: ResolvedModel) -> list[dict[str, object]]:
    """Every billed edge run once: category, profile, material, tag, storey, length, mirror.

    The one walk ``edge_trim_takeoff`` folds and ``takeoff/trim_fasteners.py`` counts off.
    """
    from typehaus.model.trim import EaveSoffit, Fascia, Flashing, MovementJoint
    from typehaus.resolve.edge_runs import edge_run_category
    from typehaus.resolve.railings.fascia_pads import pad_spans

    runs: list[dict[str, object]] = []
    for storey in model.plan.storeys:
        for element in model.plan.storey_elements(storey.tag):
            if not isinstance(element, (Fascia, EaveSoffit, Flashing, MovementJoint)):
                continue
            # A vertical run stands up the wall, so its length is its depth and its plan
            # path spans only the material's thickness. Billing the path either way would
            # charge a 25'-0" corner closure as 1-1/4" of formed metal. Mirrors
            # ``takeoff/glazing.py``'s handling of ``GlazingTrim.vertical``.
            path_m = path_length_m([p.xy_m for p in element.path])
            if getattr(element, "vertical", False):
                # ...and the two axes swap in the cross-section too: what the shop brakes
                # is the girth the plan path traces across the corner, by the material's
                # thickness. Reading ``depth`` as the face would print the whole 25' run as
                # the section.
                length_m, face_m = element.depth.meters, path_m
            else:
                length_m, face_m = path_m, element.depth.meters
            material = element.material or ""
            if isinstance(element, MovementJoint) and element.backer:
                material = f"{material} over {element.backer}"  # one installed joint per LF
            if isinstance(element, Fascia):  # bracket pads replace board (fascia_pads)
                for lo, hi, pad in pad_spans(model, element):
                    length_m -= hi - lo
                    runs.append({"category": element.kind.value, "material": pad,
                                 "profile": _section_profile(face_m, element.thickness.meters),
                                 "tag": element.tag, "storey": storey.tag,
                                 "length_m": hi - lo, "mirror": "structural_solids"})
            runs.append({
                "category": (edge_run_category(model.plan, element)
                             if isinstance(element, MovementJoint) else element.kind.value),
                "profile": _section_profile(face_m, element.thickness.meters),
                "material": material, "tag": element.tag, "storey": storey.tag,
                "length_m": length_m,
                "mirror": "structural_solids"})
    runs.extend(_derived_roof_trim(model))
    return runs


def edge_trim_takeoff(model: ResolvedModel) -> list[dict[str, object]]:
    """Lineal feet of edge trim, grouped by category, material and cross-section."""
    rows = _Rows()
    for run in edge_trim_runs(model):
        rows.add(str(run["category"]), str(run["profile"]), str(run["material"]),
                 tag=str(run["tag"]), length_m=float(run["length_m"]),  # type: ignore[arg-type]
                 mirror=str(run["mirror"]))
    return rows.finish()


def _derived_roof_trim(model: ResolvedModel) -> list[dict[str, object]]:
    """The trim a roof derives along its own edges (→ resolve/roof_trim.py).

    The drip-edge band member carries category ``cladding`` (it closes the stack edge in
    the roof's own cladding metal); it is renamed ``edge_cladding`` on the order so it
    cannot be read as a wall-cladding row. The formed drip edge (``drip_edge``, four legs
    per run) bills once per run as ``drip_flashing``, measured along its face.
    """
    runs: list[dict[str, object]] = []
    for roof in model.roofs:
        for member in roof.members:
            category = member.category
            if (category not in _DERIVED_CATEGORIES or catalog_roof_edge(member)
                    or member.connection in SHINGLE_RIDGE_CONNECTIONS):
                continue  # a shingle ridge bills in takeoff/roofing.py
            band = _BANDED_MEASURE.get(category)
            # One band per run reaches the order: the composed piece mitres as one.
            if band is not None and member.child_key.rpartition("-")[2] != band:
                continue
            runs.append({"category": _BILLED_AS.get(category, category),
                         "profile": member.profile, "material": member.material or "",
                         "tag": f"{roof.tag}:{member.child_key}", "storey": roof.storey,
                         "length_m": member.length_m, "mirror": "framing"})
    return runs
