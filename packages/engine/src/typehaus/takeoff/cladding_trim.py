"""Stock inventory for the formed cladding and roof-edge trim that has been resolved.

One section, three kinds of row: ``trim`` (a catalog piece or a custom cut, by part and
stock length), ``supply`` (closure, tape, sealant and fasteners, by the foot or each) and
``roof`` (eave, rake and ridge pieces counted from the roofs' derived edge runs: Image II
catalog parts where the roofing names that kit, else formed drip edge by the foot).
Every row carries ``count`` and ``length_ft``; a price in ``ea`` reads ``count`` and one in
``LF`` reads ``length_ft`` (``ALTERNATE_UNITS``).
"""

from __future__ import annotations

from math import ceil, dist

from typehaus.library.trim._image_ii import (
    PROFILE_VENT_CLIPS_PER_PANEL,
    PROFILE_VENT_SCREWS_PER_CLIP,
)
from typehaus.library.trim.catalog import RIB_CLOSURES, SUPPLIES, kit_part, trim_profiles
from typehaus.library.trim.metal_sales import (
    BOX_GUTTER_STRAP_SPACING_FT,
    IMAGE_II_EXTENDED_EAVE,
    IMAGE_II_FLAT_CLEAT,
    IMAGE_II_OFFSET_CLEAT,
    IMAGE_II_RAKE_CLEAT,
    IMAGE_II_RESIDENTIAL_RAKE,
    IMAGE_II_RIDGE_COVER,
    RESIDENTIAL_RAKE_FACE_IN,
    TrimProfile,
)
from typehaus.model.cladding_trim import TrimCondition
from typehaus.model.trim import Downspout, Gutter
from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve.cladding_trim.members import split_stock_run
from typehaus.resolve.cladding_trim.openings import is_window_head
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.rainscreen_strips import hung_bases, hung_heads
from typehaus.resolve.roof_edge_geometry import roof_edge_runs
from typehaus.resolve.roof_image_ii import (
    image_ii_covering,
    image_ii_ridge,
    wrapped_image_ii_edges,
)
from typehaus.takeoff.drainage import leader_length_m
from typehaus.takeoff.eave_rib_sealing import cartridge_orders, eave_run_sealing
from typehaus.takeoff.stock_packing import boards_for

#: Shear kerf per pooled cut, inches.
_SHEAR_KERF_IN = 0.25
_LAP_SEALANT_FT = 1.0
_FLAT_CLEAT_SPACING_FT = 1.5
#: Image II panel module: the vent clips go two per panel on each slope (RDM p. 41).
_PANEL_IN = 16.0
#: A ridge cover lap: telescoped 3 in, a pop rivet each side, two beads of tube sealant (p. 38).
_RIDGE_LAP_IN = 2.0
#: A field-formed gable-end closure: tube sealant down the cover's two 7 in legs, two
#: rivets per leg.
_END_CLOSURE_SEALANT_IN = 14.0
_END_CLOSURE_RIVETS = 4


def catalog_roof_edge(member) -> bool:
    """Whether a derived roof member is billed here as an Image II piece, not by edge_trim."""
    return (member.category in {"drip_edge", "ridge_closure"}
            or (member.category == "corner_trim" and member.connection == "roof:panel-rake")
            or (member.category == "ridge_cap"
                and member.connection in {"ridge:closed-cap", "ridge:vented-peak"}))


class TrimRows:
    def __init__(self) -> None:
        self.rows: dict[tuple, dict[str, object]] = {}
        self.cuts: dict[tuple, list[float]] = {}

    def add(self, kind, part, profile, stock, *, count, length_m, tag, unit="ea", note=""):
        row = self.rows.setdefault((kind, str(part), stock), {
            "kind": kind, "part": str(part), "profile": profile, "stock_length_in": stock,
            "count": 0.0, "cut_length_ft": 0.0, "unit": unit, "tags": [], "note": note})
        row["count"] = float(row["count"]) + count
        row["cut_length_ft"] = float(row["cut_length_ft"]) + length_m / M_PER_FT
        row["tags"].append(tag)

    def pool(self, kind, part, stock, length_in: float) -> None:
        """Count one cut of ``part``; ``finish`` sets the row's sticks by packing them."""
        self.cuts.setdefault((kind, str(part), stock), []).append(length_in)

    def finish(self) -> list[dict[str, object]]:
        out = []
        for key in sorted(self.rows, key=lambda k: tuple(map(str, k))):
            row = self.rows[key]
            if key in self.cuts:
                row["count"] = boards_for(self.cuts[key], key[2], _SHEAR_KERF_IN)[0]
            row["count"] = int(round(float(row["count"])))
            row["cut_length_ft"] = row["length_ft"] = round(float(row["cut_length_ft"]), 2)
            row["quantity"] = row["length_ft"] if row["unit"] == "LF" else row["count"]
            row["tags"] = sorted(set(row["tags"]))
            out.append(row)
        return out


def _part(profile: TrimProfile, stock: float, key: str) -> str:
    matches = [number for gauge, finish, length, number in profile.part_numbers
               if gauge == 24 and length == stock and finish in {"PVDF", "varies"}]
    return matches[0] if matches else key


def _listed_part(profile: TrimProfile, stock: float, key: str, plan) -> tuple[str, str]:
    """``(part, note)``. A house's own profile bills its own row at that stock length, any
    gauge or finish: the first it lists, and the note names the others."""
    library = getattr(plan, "library", None)
    if key not in (getattr(library, "trim_profiles", None) or {}):
        return _part(profile, stock, key), ""
    listed = list(dict.fromkeys(number for _, _, length, number in profile.part_numbers
                                if abs(length - stock) < 1e-6))
    if not listed:
        return key, ""
    others = ", ".join(listed[1:])
    return listed[0], f"first listed at this length; also listed: {others}" if others else ""


def _supply(rows: TrimRows, part: str, length_m: float, tag: str, *, count: float = 1.0) -> None:
    name, unit, _ = SUPPLIES[part]
    rows.add("supply", part, name, None, count=count, length_m=length_m if unit == "LF" else 0.0,
             tag=tag, unit=unit)


def _wall_trim_rows(model: ResolvedModel, rows: TrimRows) -> None:
    plan = getattr(model, "plan", None)
    materials = {m.tag: m for m in plan.library.materials if m.finish} if plan else {}
    host_wall = {o.tag: o.host_wall for o in getattr(model, "openings", ())}
    panels = {}
    for wall in getattr(model, "walls", ()):
        for layer in wall.layers:
            if layer.function == "cladding" and layer.material_ref in materials:
                panels[wall.tag] = materials[layer.material_ref]
    # A panel end on a perforated strip, or hung over its trim, takes no closure; the strip
    # bills with the screens.
    open_end = {(s.host_ref, "head" if "-HEADSTRIP-" in s.tag else "base")
                for s in model.solids
                if s.category == "bug_screen" and s.product == "PANEL_END_STRIP"}
    if plan:
        open_end |= {(tag, "head") for tag in hung_heads(model)}
        open_end |= {(tag, "base") for tag in hung_bases(model)}
    for solid in model.solids:
        if solid.category != "cladding_trim":
            continue
        if solid.product == "EPDM_BASE_ISOLATION":
            if solid.trim_length_m is None or solid.trim_length_m <= 0:
                raise ValueError(f"{solid.tag}: isolation lacks installed length")
            _supply(rows, "epdm-isolation", solid.trim_length_m, solid.tag)
            continue
        if solid.product in RIB_CLOSURES:
            if solid.trim_length_m is None or solid.trim_length_m <= 0:
                raise ValueError(f"{solid.tag}: wall-top closure lacks installed length")
            _supply(rows, solid.product, solid.trim_length_m, solid.tag)
            if bed := RIB_CLOSURES[solid.product].bed:
                _supply(rows, bed, solid.trim_length_m, solid.tag)
            continue
        profile = trim_profiles(model.plan).get(solid.product or "")
        if profile is None or solid.trim_length_m is None or solid.trim_stock_length_in is None:
            raise ValueError(f"{solid.tag}: cladding trim lacks profile or stock metadata")
        stock, length = solid.trim_stock_length_in, solid.trim_length_m
        stock_lengths = profile.stock_lengths_in
        if solid.product == "RAINSCREEN_BASE_Z":
            wall = model.wall(solid.host_ref)
            assembly = model.plan.library.resolve_assembly(wall.assembly) if wall else None
            spec = assembly.rainscreen_base_flashing if assembly else None
            stock_lengths = (round(spec.stock_length.meters / M_PER_IN, 6),) if spec else ()
        if stock not in stock_lengths or length <= 0 or length > stock * M_PER_IN + 1e-9:
            raise ValueError(f"{solid.tag}: invalid cut or stock length")
        part, note = _listed_part(profile, stock, solid.product, model.plan)
        rows.add("trim", part, profile.name, stock, count=0 if profile.pooled else 1,
                 length_m=length, tag=solid.tag, unit="LF" if profile.custom else "ea",
                 note=note)
        if profile.pooled:
            rows.pool("trim", part, stock, length / M_PER_IN)
        if solid.product == "RAINSCREEN_BASE_Z":
            if solid.tag.rsplit("-", 1)[-1] != "1":
                _supply(rows, "tube-sealant", _LAP_SEALANT_FT * M_PER_FT, solid.tag)
            continue
        host = getattr(solid, "host_ref", None)
        panel = panels.get(host_wall.get(host, host))
        closure = profile.closure
        if closure is None and panel and profile.ends_panel:
            closure = kit_part(panel, TrimCondition.PANEL_END, model.plan)
        end = ("head" if is_window_head(solid.product, model.plan)
               else "base" if solid.tag.startswith(f"TRIM-{host}-BASE-") else None)
        closed = closure and (host, end) not in open_end
        if closed:
            _supply(rows, closure, length, solid.tag)
        if profile.sill_insert and "-TRIM-SILL" in solid.tag:
            _supply(rows, profile.sill_insert, length, solid.tag)
        suffix = solid.tag.rsplit("-", 1)[-1]
        lap_index = suffix.isdigit() and int(suffix) > 1
        if profile.opening_part:  # its joint to the frame or panel
            _supply(rows, "tube-sealant", length, solid.tag)
        if lap_index and profile.lap_sealant:
            _supply(rows, "tube-sealant", _LAP_SEALANT_FT * M_PER_FT, solid.tag)
        if profile.closure_bed and closed:
            _supply(rows, profile.closure_bed, length, solid.tag)
        role = profile.fastener_role.replace("_", "-")
        fasteners = ceil(length / M_PER_IN / profile.fastener_spacing_in) * profile.fastener_rows
        fasteners += profile.lap_fasteners if lap_index else 0
        if fasteners:  # a taped-in Z drip head takes none
            _supply(rows, role, 0.0, solid.tag, count=fasteners)


def _runs(roof, suffix: str):
    """Derived edge members ending in ``suffix``, keyed on their run."""
    for member in roof.members:
        if member.child_key.endswith(suffix):
            yield member.child_key[: -len(suffix)], member


def _pieces(rows, profile, key, length_m, tag, lap_in=None, note="") -> int:
    """Bill ``length_m`` in stock sticks lapped ``lap_in``; returns the stick count."""
    lap = (profile.hem_notch_in or profile.min_lap_in) if lap_in is None else lap_in
    pieces = split_stock_run(
        length_m, tuple(v * M_PER_IN for v in profile.stock_lengths_in), lap * M_PER_IN)
    for start, end, stock in pieces:
        stock_in = round(stock / M_PER_IN, 6)
        rows.add("roof", _part(profile, stock_in, key), profile.name, stock_in, count=1,
                 length_m=end - start, tag=tag, note=note)
    return len(pieces)


def roof_face_in(member) -> float:
    return (member.z1_m - member.z0_m) / M_PER_IN


def _eave_pieces(rows, length_m, tag, cleat: bool = True) -> None:
    _pieces(rows, IMAGE_II_EXTENDED_EAVE, "IMAGE_II_EXTENDED_EAVE", length_m, tag,
            note="specify pitch")
    if cleat:
        _pieces(rows, IMAGE_II_OFFSET_CLEAT, "IMAGE_II_OFFSET_CLEAT", length_m, tag, 0.0)


def roof_edge_rows(model: ResolvedModel, rows: TrimRows) -> None:
    for roof in model.roofs:
        # A derived drip on a fascia edge: its face is graded against the stock rake leg.
        catalog = image_ii_covering(model, roof)
        for run, face in _runs(roof, "-drip-edge-face"):
            tag = f"{roof.tag}:{run}"
            if not catalog:
                _formed_drip(rows, run, face, tag)
            elif run.startswith("eave"):
                _eave_pieces(rows, face.length_m, tag)
            else:
                _rake(rows, face.length_m, tag, roof_face_in(face), barge=True)
        # The Image II catalog pieces on the wrapped edges (roof_image_ii) are the stock by design.
        # The pan hems onto the Extended Eave's own lip, no cleat (RDM 5/2024 p. 31).
        for run, member in _runs(roof, "-image-ii-eave"):
            _eave_pieces(rows, member.length_m, f"{roof.tag}:{run}", cleat=False)
        # A rake's foot over the eave leg is the same stock piece, notched at the corner.
        feet = dict(_runs(roof, "-image-ii-rake-foot"))
        for run, member in _runs(roof, "-image-ii-rake"):
            barge = _has_barge(model, roof, run)
            foot = feet[run].length_m if run in feet else 0.0
            _rake(rows, member.length_m + foot, f"{roof.tag}:{run}", barge=barge)
        for member in roof.members:
            if member.category != "ridge_cap":
                continue
            tag = f"{roof.tag}:{member.child_key}"
            if member.connection not in {"ridge:closed-cap", "ridge:vented-peak"}:
                continue
            if not image_ii_ridge(model, roof):
                material = member.material or "unstated"
                rows.add("roof", f"formed-ridge-cap-{material}", f"Formed ridge cap, {material}",
                         None, count=1, length_m=member.length_m, tag=tag, unit="LF")
                continue
            laps = _pieces(rows, IMAGE_II_RIDGE_COVER, "IMAGE_II_RIDGE_COVER", member.length_m,
                           tag, _RIDGE_LAP_IN, "specify pitch") - 1
            if member.connection == "ridge:closed-cap":
                _supply(rows, "58603XX", 2 * member.length_m, tag)
            else:
                # RDM p. 41 on both slopes: vent, 2 clips per panel, 2 screws and 1 rivet per clip.
                clips = 2 * PROFILE_VENT_CLIPS_PER_PANEL * ceil(member.length_m / M_PER_IN
                                                                / _PANEL_IN)
                _supply(rows, "6441899", 2 * member.length_m, tag)
                _supply(rows, "6540000", 0.0, tag, count=clips)
                _supply(rows, "8215100", 0.0, tag, count=PROFILE_VENT_SCREWS_PER_CLIP * clips)
                _supply(rows, "trim-pop-rivet", 0.0, tag, count=clips)
            _supply(rows, "6403899", 4 * member.length_m, tag)
            if laps:
                _supply(rows, "tube-sealant", 2 * laps * _LAP_SEALANT_FT * M_PER_FT, tag)
                _supply(rows, "trim-pop-rivet", 0.0, tag, count=2 * laps)
        for member in roof.members:
            if member.connection == "ridge:end-closure":
                tag = f"{roof.tag}:{member.child_key}"
                _supply(rows, "ridge-end-closure", 0.0, tag)
                _supply(rows, "tube-sealant", _END_CLOSURE_SEALANT_IN * M_PER_IN, tag)
                _supply(rows, "trim-pop-rivet", 0.0, tag, count=_END_CLOSURE_RIVETS)


def _eave_sealing_rows(model: ResolvedModel, rows: TrimRows) -> None:
    """Labour by run, so allocation survives; sealant once, in whole pooled cartridges."""
    for run in eave_run_sealing(model):
        if run.terminations:
            _supply(rows, "eave-rib-plug", 0.0, run.tag, count=run.terminations)
        _supply(rows, "eave-hem-bead", run.hem_length_m, run.tag)
        _supply(rows, run.tape_part, run.tape_length_m, run.tag)
    for order in cartridge_orders(model):
        name = SUPPLIES[order.sealant_part][0]
        rows.add("supply", order.sealant_part, name, None, count=order.cartridges, length_m=0.0,
                 tag=order.tags[0], unit="ea",
                 note=f"{order.gross_volume_in3:.1f} cu in including waste")
        rows.rows[("supply", order.sealant_part, None)]["tags"].extend(order.tags[1:])


def _has_barge(model: ResolvedModel, roof, key: str) -> bool:
    """Whether the run ``key`` hangs on a fascia (barge) board, the one the flat cleat fixes to.

    A wrapped edge has no board under it (the house's rakes, and a garage or canopy gable
    that another roof continues across), so it takes the rake and its cleat but no flat cleat.
    """
    run = next(r for r in roof_edge_runs(roof) if r.key == key)
    return run.edge_name not in wrapped_image_ii_edges(model, roof)


def _formed_drip(rows, run: str, face, tag: str) -> None:
    """A drip edge on a roofing that names no catalog kit: bent from coil, billed by the foot."""
    where = "eave" if run.startswith("eave") else "rake"
    material = face.material or "unstated"
    rows.add("roof", f"formed-drip-edge-{where}-{material}",
             f"Formed {where} drip edge, {material}", None, count=1, length_m=face.length_m,
             tag=tag, unit="LF")


def _rake(rows, length_m, tag, face_in: float = RESIDENTIAL_RAKE_FACE_IN, *,
          barge: bool) -> None:
    """A stock Residential Rake 52126XX and its cleats; a face past its leg bills by the foot."""
    if face_in > RESIDENTIAL_RAKE_FACE_IN + 1e-6:
        rows.add("roof", f"custom-rake-edge-{face_in:.3f}in",
                 f"Custom rake edge, {face_in:.3f} in face (stock leg is 2-5/8 in)", None,
                 count=1, length_m=length_m, tag=tag, unit="LF")
        return
    _pieces(rows, IMAGE_II_RESIDENTIAL_RAKE, "IMAGE_II_RESIDENTIAL_RAKE", length_m, tag, 1.0)
    _pieces(rows, IMAGE_II_RAKE_CLEAT, "IMAGE_II_RAKE_CLEAT", length_m, tag, 0.0)
    if barge:
        rows.add("roof", _part(IMAGE_II_FLAT_CLEAT, 122.0, "IMAGE_II_FLAT_CLEAT"),
                 IMAGE_II_FLAT_CLEAT.name, None,
                 count=ceil(length_m / M_PER_FT / _FLAT_CLEAT_SPACING_FT) + 1, length_m=0.0,
                 tag=tag)


def _catalog_gutter_rows(model: ResolvedModel, rows: TrimRows) -> None:
    """Catalog box gutters by part: the sticks, a lap bead per joint, end caps, straps, rivets.

    One left and one right end cap close each run, and straps hang at
    ``BOX_GUTTER_STRAP_SPACING_FT`` with one at each end, each on a pop rivet.
    """
    plan = getattr(model, "plan", None)
    if plan is None:
        return
    for storey in plan.storeys:
        for element in plan.storey_elements(storey.tag):
            profile = trim_profiles(model.plan).get(getattr(element, "product", None) or "")
            if not isinstance(element, Gutter) or profile is None:
                continue
            points = [p.xy_m for p in element.path]
            length_m = sum(dist(a, b) for a, b in zip(points[:-1], points[1:], strict=True))
            stock_m = tuple(v * M_PER_IN for v in profile.stock_lengths_in)
            pieces = split_stock_run(length_m, stock_m, profile.min_lap_in * M_PER_IN)
            for start, end, stock in pieces:
                stock_in = round(stock / M_PER_IN, 6)
                part, note = _listed_part(profile, stock_in, element.product, plan)
                rows.add("trim", part, profile.name, stock_in, count=1,
                         length_m=end - start, tag=element.tag, note=note)
            if len(pieces) > 1:
                _supply(rows, "tube-sealant", _LAP_SEALANT_FT * M_PER_FT * (len(pieces) - 1),
                        element.tag)
            _supply(rows, "58081XX", 0.0, element.tag)
            _supply(rows, "58082XX", 0.0, element.tag)
            straps = ceil(length_m / M_PER_FT / BOX_GUTTER_STRAP_SPACING_FT) + 1
            _supply(rows, "58092XX", 0.0, element.tag, count=straps)
            _supply(rows, "trim-pop-rivet", 0.0, element.tag, count=straps)


def catalog_leader_strap_tags(plan) -> frozenset[str]:
    """Connectors a catalog leader bills as its own strap (58110XX), not as hardware."""
    return frozenset(
        ref for element in plan.all_elements() if isinstance(element, Downspout)
        and trim_profiles(plan).get(element.product or "") is not None
        for ref in element.clamp_refs)


def _catalog_leader_rows(model: ResolvedModel, rows: TrimRows) -> None:
    """Catalog leaders by part: the sticks, a 95 deg elbow pair per gooseneck, a strap at each
    authored strap station, and the adapter into a buried round extension."""
    plan = getattr(model, "plan", None)
    if plan is None:
        return
    for element in plan.all_elements():
        profile = trim_profiles(model.plan).get(getattr(element, "product", None) or "")
        if not isinstance(element, Downspout) or profile is None:
            continue
        stock_m = tuple(v * M_PER_IN for v in profile.stock_lengths_in)
        for start, end, stock in split_stock_run(leader_length_m(element), stock_m,
                                                 profile.min_lap_in * M_PER_IN):
            stock_in = round(stock / M_PER_IN, 6)
            part, note = _listed_part(profile, stock_in, element.product, plan)
            rows.add("trim", part, profile.name, stock_in, count=1, length_m=end - start,
                     tag=element.tag, note=note)
        if element.outlet is not None and element.outlet.xy_m != element.position.xy_m:
            _supply(rows, "58102XX", 0.0, element.tag, count=2)
        if element.clamp_refs:
            _supply(rows, "58110XX", 0.0, element.tag, count=len(element.clamp_refs))
        if element.extension is not None:
            _supply(rows, "leader-rect-round-adapter", 0.0, element.tag)


def cladding_trim_takeoff(model: ResolvedModel) -> list[dict[str, object]]:
    """Group cut pieces by catalog part and purchased stock length, with their supplies.

    A piece is ordered independently, except the straight cuts of a ``pooled`` profile,
    which are packed first-fit-decreasing into stock sticks.
    """
    rows = TrimRows()
    _wall_trim_rows(model, rows)
    _catalog_gutter_rows(model, rows)
    _catalog_leader_rows(model, rows)
    if getattr(model, "roofs", None):
        roof_edge_rows(model, rows)
        _eave_sealing_rows(model, rows)
    return rows.finish()
