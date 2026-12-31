"""WP5 — model.json serialization contract: every member dict carries a pre-resolved
cross-section (the UI never parses ``profile`` strings itself)."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from pathlib import Path

import pytest

from typehaus.resolve import resolve
from typehaus.quantities import inch
from typehaus.server.model_json import model_to_dict
from typehaus.source import load_plan
from _helpers import CATLIN as CATLIN_DIR



@pytest.fixture(scope="module")
def catlin_payload(catlin_model_ro):
    return model_to_dict(catlin_model_ro)


@pytest.fixture(scope="module")
def catlin_provenance_payload(catlin_model):
    result = load_plan(CATLIN_DIR)
    return model_to_dict(catlin_model, provenance=result.provenance)


def _all_members(payload):
    for wall in payload["walls"]:
        yield from wall["members"]
        yield from wall["skin"]
    for roof in payload["roofs"]:
        yield from roof["members"]
    for floor in payload["floors"]:
        yield from floor["members"]
    for stair in payload["stairs"]:
        yield from stair["members"]


def test_every_member_carries_shape_width_depth(catlin_payload):
    members = list(_all_members(catlin_payload))
    assert members
    for member in members:
        assert member["shape"] in ("rect", "i_joist", "floor_truss", "roof_truss")
        assert member["width_m"] > 0
        assert member["depth_m"] > 0


def test_a_roof_truss_serializes_as_one_member_with_its_chord_section(catlin_payload):
    """One member per truss, and the section it carries is the CHORD, not the truss.

    The viewer draws the fink inside the member's envelope (ui/src/three/roofTruss.ts), so
    what it needs from the section is the chord depth and the truss's own thickness; the
    heel-to-peak height is z1_m - z0_m and belongs to the member, never to the profile. The
    heel and the eave tails it also needs ride ``truss``, which no other member carries.
    """
    garage = next(r for r in catlin_payload["roofs"] if r["tag"] == "RF-GARAGE")
    trusses = [m for m in garage["members"] if m["category"] == "roof_truss"]
    assert len(trusses) == 13
    for truss in trusses:
        assert truss["shape"] == "roof_truss"
        assert truss["profile"] in ("24 roof truss", "24 gable roof truss")
        # The SBCA standard heel at 4:12, at the outside face of bearing (#108).
        assert truss["truss"]["heel_m"] == pytest.approx((3.5 * 10 ** 0.5 / 3 + 0.25) * 0.0254)
        assert truss["truss"]["tail_lo_m"] > 0 and truss["truss"]["tail_hi_m"] > 0
        assert truss["flange_thickness_m"] == pytest.approx(3.5 * 0.0254)
        assert truss["width_m"] == pytest.approx(1.5 * 0.0254)
        # The envelope stands well past its own chord: that is the truss, not a 2x4.
        assert truss["z1_m"] - truss["z0_m"] > 1.0
    assert len([t for t in trusses if t["truss"]["gable"]]) == 2
    assert not [m for m in garage["members"]
                if m["category"] in {"top_chord", "bottom_chord", "truss_web", "truss_heel"}]
    # Nothing but a truss carries the field: it is null on every other member in the house.
    assert not [m for r in catlin_payload["roofs"] for m in r["members"]
                if m.get("truss") is not None and m["category"] != "roof_truss"]


def test_member_key_is_unique_within_its_parent(catlin_payload):
    """``<parent uid>/<member key>`` is the per-member identity the 3D panel picks with.

    Per-stud selection resolves an InstancedMesh instanceId back to a member; the id it
    stores must survive a rebuild, so it has to be the engine's own semantic child key
    (``stud-007``, ``plate-bottom``) and not a draw-call index. That only works if the key
    is unique inside its parent — assert it for every framed parent in the house.
    """
    parents = [
        *((w["uid"], w["members"]) for w in catlin_payload["walls"]),
        *((r["uid"], r["members"]) for r in catlin_payload["roofs"]),
        *((f["uid"], f["members"]) for f in catlin_payload["floors"]),
        *((s["uid"], s["members"]) for s in catlin_payload["stairs"]),
    ]
    assert parents
    seen = set()
    for uid, members in parents:
        keys = [m["key"] for m in members]
        assert all(keys), f"{uid} has a member with an empty key"
        assert len(set(keys)) == len(keys), f"{uid} repeats a member key"
        seen.update(f"{uid}/{key}" for key in keys)
    assert len(seen) == sum(len(members) for _, members in parents)


def test_group_keys_collect_sticks_of_one_part(catlin_payload):
    """A group is scoped to its parent (``<parent uid>/<group>``): one part, one category."""
    groups: dict[tuple[str, str], list[dict]] = {}
    for roof in catlin_payload["roofs"]:
        for member in roof["members"]:
            if member.get("group"):
                groups.setdefault((roof["uid"], member["group"]), []).append(member)
    assert any(g.endswith("-drip-edge") for _, g in groups)
    assert any(g.endswith("-gutter") for _, g in groups)
    assert all(len({m["category"] for m in ms}) == 1 for ms in groups.values())
    assert all(len(ms) > 1 for ms in groups.values())
    railed = [s for s in catlin_payload["solids"] if s.get("group") and s.get("host_ref")]
    assert railed and all(s["group"] == s["host_ref"] for s in railed)


def test_every_member_carries_its_resolved_length(catlin_payload):
    """The inspector reports a picked stud's length from ``length_m``, not from p0/p1: a
    raked rafter's plan run is shorter than the stick, and a vertical stud has no run at all.
    """
    members = list(_all_members(catlin_payload))
    assert members
    assert all(member["length_m"] > 0 for member in members)


def test_skin_members_carry_a_material_and_lumber_does_not(catlin_payload):
    """The viewer colours a member by material when it has one, by category otherwise.

    Without the material the wall->roof closure and the roof-edge band fall through to the
    grey category fallback, which is what made the garage gable read as unwanted fill and
    left the house's standing seam stopping short of the roof's.
    """
    members = list(_all_members(catlin_payload))
    assert all("material" in member for member in members)
    house = next(r for r in catlin_payload["roofs"] if r["tag"] == "RF-HOUSE")
    # The house edge is a continuous standing-seam wrap (flush edge, one skin wall→roof)
    # capped by the catalog Image II eave and rake, ordered in RF-HOUSE's own `edge_trim_material` rather
    # than the roofing's stock — the charcoal accent coil that makes a zero-overhang rake
    # legible. What matters here: it names *a* material, so neither renderer falls back to
    # category grey — and it carries the ring the viewer sweeps.
    trims = [m for m in house["members"] if "-image-ii-" in m["key"]]
    assert trims and all(m["material"] == "metal-dark-exterior" for m in trims)
    assert all(len(m["section_ring"]) >= 4 for m in trims)
    # The ridge cap is part of the same outline, so it follows the same coil — and the
    # garage orders its own, in a different colour, for the same reason.
    house_cap = [m for m in house["members"] if m["category"] == "ridge_cap"]
    assert house_cap and all(m["material"] == "metal-dark-exterior" for m in house_cap)
    garage = next(r for r in catlin_payload["roofs"] if r["tag"] == "RF-GARAGE")
    # The garage wall's gable skin carries the GARAGE WALL's own metal, not the house's. The
    # catlin skin is four material tags in one `skin_family` (mechanically seamed house
    # roof, snap-lock house walls, 24 ga nail-strip garage roof, 7/8" corrugated garage
    # walls), so what this asserts is the skin naming a real skin material rather than a
    # specific one — name the tag and this test breaks every time a gauge or profile
    # changes.
    # (A gable, W-G-N: a standard heel leaves the eave walls no heel band to close, #108.)
    wall = next(w for w in catlin_payload["walls"] if w["tag"] == "W-G-N")
    gable = [m for m in wall["skin"] if m["category"] == "cladding"]
    assert gable and all(m["material"].startswith(("standing-seam", "corrugated"))
                          for m in gable)
    # The garage's cap is trim coil, not the roofing's own stock, and it is the SAME coil as
    # the fascia under it. RF-GARAGE authors `edge_trim_material`, so its vented ridge cap
    # takes the house's one exterior dark like the six fascia pieces do (it wore "Copper
    # Penny" metallic 2026-08-26 to 2026-09-08). The two are named through DIFFERENT fields —
    # this one is the Roof's, the fascia's is the FasciaBoard's — with nothing else keeping
    # them in step, so both are pinned exactly here rather than by prefix: a cap that quietly
    # reverted to the roofing stock, or a colour changed in one place only, is precisely the
    # drift this can catch, and neither looks like a bug in any render — each looks like a
    # choice.
    garage_cap = [m for m in garage["members"] if m["category"] == "ridge_cap"]
    assert garage_cap and all(m["material"] == "metal-dark-exterior" for m in garage_cap)
    garage_fascia = [m for m in garage["members"] if m["category"] == "fascia"]
    assert garage_fascia and {m["material"] for m in garage_fascia} == {"spf", "metal-dark-exterior"}
    studs = [m for m in house["members"] if m["category"] == "rafter"]
    assert studs and all(m["material"] is None for m in studs)


def test_construction_returns_serialize_with_their_overlay_metadata(catlin_payload):
    """ConstructionRule returns reach the browser as their own records, not as solids — the
    Inspector needs the lap / sealant / flashing / returning-layer data that a solid mirror
    cannot carry.
    """
    returns = catlin_payload["construction_returns"]
    assert returns
    assert not [s for s in catlin_payload["solids"] if s["category"].startswith("return:")]
    uids = [r["uid"] for r in returns]
    assert uids == sorted(uids)
    for record in returns:
        assert record["material_ref"]
        assert record["tag"].startswith("CR-")
        assert len(record["outline"]) >= 3
        assert record["z1_m"] > record["z0_m"]
        assert record["length_m"] > 0.0
        assert record["element_tags"]


def test_second_floor_joists_are_i_joists(catlin_payload):
    """The east half is an I-joist; the west half is a floor_truss, which shares the same
    "flange" fields as an I-joist deliberately."""
    east = next(f for f in catlin_payload["floors"] if f["tag"] == "FS-S-EAST")
    east_joists = [m for m in east["members"] if m["category"] == "joist"]
    assert east_joists
    assert all(m["shape"] == "i_joist" for m in east_joists)
    assert all(m["flange_width_m"] is not None for m in east_joists)

    west = next(f for f in catlin_payload["floors"] if f["tag"] == "FS-S-WEST")
    west_joists = [m for m in west["members"] if m["category"] == "joist"]
    assert west_joists
    assert all(m["shape"] == "floor_truss" for m in west_joists)
    assert all(m["flange_width_m"] is not None for m in west_joists)


def test_stud_carries_orient(catlin_payload):
    wall = next(w for w in catlin_payload["walls"] if w["tag"] == "W-M-S1")
    studs = [m for m in wall["members"] if m["category"] == "stud"]
    assert studs
    assert all(m["orient"] is not None and len(m["orient"]) == 2 for m in studs)


def test_a_tapered_member_carries_its_own_plan_width():
    from typehaus.resolve.model import FramedMember
    from typehaus.server.model_json_shared import _member_json

    # Independent of the retired polycarbonate canopy: preserve the wire contract.
    member = FramedMember("WEDGE", "taper", "wedge", "2x4", (0, 0), (1, 0),
                          0, 0.01, 1, z0_end_m=0, z1_end_m=0.03, plan_width_m=0.0889)
    assert _member_json(member)["plan_width_m"] == pytest.approx(0.0889)
    ordinary = FramedMember("STUD", "stud", "stud", "2x4", (0, 0), (0, 0), 0, 2, 2)
    assert _member_json(ordinary)["plan_width_m"] is None


def test_roofs_carry_bearing_datum_and_layer_edge_setbacks(catlin_payload):
    """model.json contract: every roof serializes ``bearing_z_m`` and
    ``layer_edge_setbacks``; the rafter-framed house roof's deck plane at the footprint edge
    rides 8.15" above the plate (the TJI's plumb depth, less the 2 1/2" seat's 1 1/4" notch,
    less 7 3/4" of run out to the edge at 6:12, decision #109) and its setbacks step
    monotonically outward through the stack, whatever the stack happens to be.

    The layer NAMES are read off the assembly rather than typed in — the property being
    asserted (each layer sets back no further than the one under it, so no layer oversails
    the one it lands on) holds regardless of what those names are, which is what a
    hard-coded name list was hiding."""
    from typehaus.quantities import inch

    for roof in catlin_payload["roofs"]:
        assert "bearing_z_m" in roof
        assert "layer_edge_setbacks" in roof
    house = next(r for r in catlin_payload["roofs"] if r["tag"] == "RF-HOUSE")
    assert house["eave_z_m"] - house["bearing_z_m"] == pytest.approx(
        inch(11.875 * 1.25 ** 0.5 - 2.5 / 2.0 - 7.75 / 2.0).meters)
    entries = house["layer_edge_setbacks"]
    assert len(entries) >= 2, entries
    for edge in ("west", "east", "south", "north"):
        steps = [entry[edge] for entry in entries]
        assert steps == sorted(steps, reverse=True), (edge, entries)
    garage = next(r for r in catlin_payload["roofs"] if r["tag"] == "RF-GARAGE")
    assert garage["layer_edge_setbacks"] == []  # truss roof deferred


def test_ridge_member_carries_its_section(catlin_payload):
    roof = next(r for r in catlin_payload["roofs"] if r["tag"] == "RF-HOUSE")
    beams = [m for m in roof["members"] if m["category"] == "ridge_beam"]
    assert len(beams) == 1
    assert beams[0]["plies"] == 1
    assert beams[0]["shape"] == "rect"


@pytest.mark.slow
def test_opening_kind_serializes_all_interchange_categories(catlin_model):
    model = deepcopy(catlin_model)
    source = model.openings[0]
    model.openings[0] = replace(source, kind="rough_opening", is_door=False, type_ref=None)

    payload = model_to_dict(model)
    kinds = {opening["kind"] for opening in payload["openings"]}
    assert {"door", "window", "rough_opening"} <= kinds
    rough = next(opening for opening in payload["openings"] if opening["kind"] == "rough_opening")
    assert rough["is_door"] is False


def test_openings_serialize_swing_and_framing_overlays(catlin_payload):
    door = next(opening for opening in catlin_payload["openings"] if opening["is_door"])
    assert len(door["swing_clearance"]) == 10
    assert len(door["framing_bumper"]) == 4


def test_the_brick_reveals_are_flat_headed(catlin_brick_model_ro):
    """The veneer's two reveals carry a steel lintel each since 2026-11-23 (decision 11), so
    neither serializes a rise; the field itself is exercised by the synthetic-arch tests.
    Brick is variant ``court-face-brick`` since 2026-11-24."""
    payload = model_to_dict(catlin_brick_model_ro)
    reveals = {opening["tag"]: opening for opening in payload["openings"]
               if opening["tag"].startswith("AO-B-BRICK-")}
    assert set(reveals) == {"AO-B-BRICK-WIN", "AO-B-BRICK-DOOR"}
    assert all(r["arch_rise_m"] == 0 for r in reveals.values())


def test_site_context_serializes_grade_parcel_and_spot_elevations(catlin_payload):
    site = catlin_payload["site"]
    assert {"grade_m", "parcel", "spot_elevations"} <= site.keys()
    assert site["grade_m"] is None or isinstance(site["grade_m"], float)
    assert isinstance(site["parcel"], list)
    assert all(set(spot) == {"position", "elevation_m", "kind"}
               for spot in site["spot_elevations"])
    # "structure" is the sunken-court floor and the retaining cap: real elevations the UI
    # may draw, and the reason an elevation's ground line does not pass through them.
    assert {spot["kind"] for spot in site["spot_elevations"]} == {"grade", "structure"}


def test_model_json_serializes_finished_height_above_average_grade(catlin_payload):
    summary = catlin_payload["building_height_summary"]
    # -2'-10": grade sits that far below the main floor, and the zoning height every roof
    # is measured for grew by exactly that much with it.
    assert summary["average_ground_grade_m"] == pytest.approx(-0.8636)
    # RF-BW-CANOPY joined the summary on 2026-09-10. Every roof is measured, including one
    # on the garage storey — a low canopy cannot be left out of a zoning height just because
    # it is obviously not the tallest thing on the site.
    assert {row["roof_tag"] for row in summary["roofs"]} == {"RF-HOUSE", "RF-GARAGE",
                                                            "RF-BW-CANOPY"}
    assert all(row["peak_above_grade_m"] > row["midpoint_above_grade_m"] > 0
               for row in summary["roofs"])


def test_project_serializes_the_active_clearance_code_profile(catlin_payload):
    assert "active_code_profile" in catlin_payload["project"]


def test_catalog_materials_carry_both_vapour_fields_and_their_source(catlin_payload):
    """Both permeance fields must cross the UI boundary, and they are not interchangeable.

    ``permeability_perm_in`` is perm-*inch* (scales with depth); ``vapor_permeance_perms`` is the
    finished product's ASTM E96 permeance and wins outright. A consumer given only the first
    would divide a whole-sheet rating by a thickness and invent a number nobody measured —
    which is precisely what ``Material.vapor_permeance_at`` refuses to do. Catlin authors
    whole-sheet perms for zip-r, the air barrier, and standing seam, so a regression that
    drops the field is visible here rather than as a silently wrong lens reading.
    """
    materials = {m["tag"]: m for m in catlin_payload["catalog"]["materials"]}
    assert materials, "the catalog must publish its materials"
    for material in materials.values():
        assert {"permeability_perm_in", "vapor_permeance_perms", "source"} <= material.keys()

    sheet_rated = {tag: m["vapor_permeance_perms"] for tag, m in materials.items()
                   if m["vapor_permeance_perms"] is not None}
    assert sheet_rated, "sheet goods author a whole-sheet permeance"
    # 0.0 is a sourced vapour barrier, not missing data — it must survive as a float.
    assert all(isinstance(value, float) for value in sheet_rated.values())


def test_provenance_carries_the_editable_flag(catlin_provenance_payload):
    """model.json contract: every provenance record says whether writeback can target it.
    Editable-scanned elements ship editable=True; runtime-captured (params-generated)
    ones ship editable=False with the generating file — the UI's read-only badge."""
    walls = {w["tag"]: w for w in catlin_provenance_payload["walls"]}
    authored = walls["W-B-S1"]["provenance"]  # plan/storeys/basement.py, editable
    assert authored is not None and authored["editable"] is True
    generated = walls["W-SG-S"]["provenance"]  # params/sunken_garden.py, captured
    assert generated is not None
    assert generated["editable"] is False
    assert generated["file"] == "params/sunken_garden.py"
    assert generated["line"] > 0


def test_catalog_assembly_editability_requires_editable_provenance(catlin_provenance_payload):
    assemblies = catlin_provenance_payload["catalog"]["assemblies"]
    assert assemblies
    for assembly in assemblies:
        prov = assembly["provenance"]
        assert assembly["editable"] == bool(prov and prov["editable"])
    assert any(a["editable"] for a in assemblies)


def test_variant_catalog_defaults_to_an_empty_block(catlin_payload):
    """A house with no variants.toml still serializes ``variants``, so the UI's picker reads
    one stable key instead of probing for it."""
    assert catlin_payload["variants"] == {"areas": [], "declared": [], "picks": [], "notes": []}


def test_variant_catalog_threads_declared_variants_into_the_payload(catlin_model, starter_dir):
    import json

    from typehaus.server.model_json import load_variant_catalog

    specs = load_variant_catalog(starter_dir)
    assert specs["declared"], "the starter house declares variants"
    payload = model_to_dict(catlin_model, variants=specs)
    names = [entry["name"] for entry in payload["variants"]["declared"]]
    assert names == ["as-authored", "zip-plain", "osb-housewrap", "2x4-ci-vinyl", "zip-r6-kraft", "finished-basement"]
    swap = next(entry for entry in payload["variants"]["declared"] if entry["name"] == "2x4-ci-vinyl")
    assert swap["assembly_swaps"] == {"HOUSE_WALL_2X6_ISS_VINYL": "HOUSE_WALL_2X4_CI_VINYL",
                                      "HOUSE_WALL_2X6_ISS_VINYL_S": "HOUSE_WALL_2X4_CI_VINYL"}
    # The payload must stay JSON-serializable end to end (specs are dataclasses upstream).
    json.dumps(payload["variants"])


def test_load_variant_catalog_degrades_gracefully(tmp_path):
    """Neither an absent nor a malformed variants.toml may break model.json emission; a
    malformed one says why."""
    from typehaus.server.model_json import load_variant_catalog

    empty = {"areas": [], "declared": [], "picks": [], "notes": []}
    assert load_variant_catalog(None) == load_variant_catalog(tmp_path) == empty
    (tmp_path / "variants.toml").write_text("[[variant]]\n# no name -> loader error\n")
    broken = load_variant_catalog(tmp_path)
    assert "needs a name" in broken.pop("error") and broken == empty


def test_stairs_payload_carries_landing_depth(catlin_payload):
    stairs = {stair["tag"]: stair for stair in catlin_payload["stairs"]}
    assert "landing_depth_m" in stairs["ST-B2M"]
    # ST-B2M authors landing_depth=ft(4, 2.875), run to W-B-N2 (2026-09-24; was the R311.7.6
    # minimum ft(3)) — the payload carries the *authored* value, which the resolver then
    # floors at the flight width. A winder authors none (test_winder_exports.py).
    assert stairs["ST-B2M"]["landing_depth_m"] == pytest.approx(inch(50.875).meters)
    for tag, stair in stairs.items():
        if tag == "ST-S2A":  # a spiral's depth is its walkline chord
            continue
        if tag == "ST-BW-ENTRY":
            # 24" -> 18" on 2026-09-10, when the flight became four composite BOX tiers on
            # 42" footings instead of a cut-stringer run (AN-BW-TIERS). The tread is the
            # tier's full depth and there is no nose, so tread and going are the same 18".
            assert stair["tread_depth_m"] == pytest.approx(inch(18).meters)
            assert stair["nosing_depth_m"] == 0
            assert stair["going_depth_m"] == pytest.approx(inch(18).meters)
            continue
        assert stair["tread_depth_m"] == pytest.approx(inch(11).meters)
    # The two EXTERIOR flights are the exception and each states why in its own source: 11"
    # boards with NO nose, so the going is the full 11". ST-G-SERVICE keeps the 3'-8" run the
    # four concrete treads it replaced occupied; ST-SG-PORCH (2026-09-03) borrows the same
    # pattern to reach grade off the porch. Neither has a shaft to fit inside, so the
    # compaction a nose buys is worth nothing on either.
        if tag in ("ST-G-SERVICE", "ST-SG-PORCH"):
            assert stair["going_depth_m"] == pytest.approx(inch(11).meters)
            assert stair["nosing_depth_m"] == 0.0
            continue
        assert stair["going_depth_m"] == pytest.approx(inch(10).meters)
        assert stair["nosing_depth_m"] == pytest.approx(inch(1).meters)


def test_every_payload_key_has_a_ui_type(catlin_payload):
    """The wire contract's cheap enforcement (→ Phase 5): every top-level key
    ``model_to_dict`` emits must have a matching field on ``ui/src/model/types.ts``'s
    ``Model`` interface. Line-scraping the field names out of the TS source is crude, but it
    needs no TS toolchain and it catches exactly the failure mode that matters: a key
    present in one language and absent in the other.
    """
    types_ts = (
        Path(__file__).resolve().parents[3] / "ui" / "src" / "model" / "types.ts"
    ).read_text()
    start = types_ts.index("export interface Model {")
    end = types_ts.index("\n}", start)
    body = types_ts[start:end]
    ts_fields = {
        line.split(":", 1)[0].strip().rstrip("?")
        for line in body.splitlines()
        if ":" in line and not line.strip().startswith("//")
    }
    missing = sorted(set(catlin_payload) - ts_fields)
    assert not missing, (
        f"model_to_dict emits {missing} but ui/src/model/types.ts's Model interface "
        "has no matching field(s) — the UI cannot see this data"
    )


def test_every_wall_carries_its_authored_kind(catlin_payload):
    """The wall payload names the constructor, so the UI can address it for writeback.

    A writeback op matches the constructor `Name` literally (source/writeback_py._call_kind),
    so an editor that sent `type: "Wall"` for every wall could never patch a FoundationWall —
    the op routed to no file and the server answered 422.
    """
    walls = catlin_payload["walls"]
    assert walls
    for wall in walls:
        assert wall["kind"] in ("Wall", "FoundationWall"), wall["tag"]
    by_tag = {w["tag"]: w for w in walls}
    assert by_tag["W-B-S1"]["kind"] == "FoundationWall"
    assert by_tag["W-B-S1"]["is_foundation"] is True
    # And a plain framed wall is still spelled "Wall" — the kind is the class, not a flag.
    assert any(w["kind"] == "Wall" for w in walls)


def test_catalog_wood_appearance_preserves_species_and_finish_exceptions(catlin_payload):
    from typehaus.library.wood_appearance import NATURAL_WOOD_COLORS

    materials = {m["tag"]: m for m in catlin_payload["catalog"]["materials"]}
    for tag in ("cherry-trim", "cherry-shiplap", "ash-6q", "elm-timber", "walnut-counter",
                "ash-stool-6q", "ash-counter-6q", "elm-mantel-12q",
                "elm-slat-6q", "catlin-sauna-shiplap", "locust-trim"):
        material = materials[tag]
        assert material["color"] == NATURAL_WOOD_COLORS[material["species"]]
    # The owner's oak is red oak under one bleached Nordic finish, not its natural colour.
    for tag in ("oak-floor-custom", "oak-floor-bought", "oak-trim", "oak-tread", "oak-riser", "oak-8q"):
        assert materials[tag]["species"] == "red-oak"
        assert materials[tag]["color"] == "#d6c9b3"
    assert materials["catlin-sauna-shiplap"]["wood_surface"] == "unfinished"
    assert materials["locust-trim"]["wood_surface"] == "unfinished"
    assert materials["oak-shiplap-painted"]["wood_surface"] == "painted"
    assert materials["walnut-counter"]["finish"] == "clear-satin-hardwax-oil"


def test_alarms_are_served_at_the_shared_alarm_point(catlin_model_ro, catlin_payload):
    from typehaus.resolve.alarms import alarm_xy
    from typehaus.resolve.room_floor import room_finished_floor_elevation

    alarms = catlin_payload["alarms"]
    assert alarms
    for record in alarms:
        alarm = catlin_model_ro.plan.by_tag(record["tag"])
        expected = alarm_xy(alarm, catlin_model_ro.plan.by_tag(alarm.room) if alarm.room else None)
        assert (record["x"], record["y"]) == expected
        assert record["z"] is not None, record["tag"]  # the viewer skips a head with no z
    hall = next(record for record in alarms if record["tag"] == "AL-S-HALL")
    assert hall["mount"] == "ceiling"
    # No deck over the trussed garage: the head sits on its ceiling board's underside.
    ceiling = next(c for c in catlin_model_ro.ceilings if c.room_ref == "RM-GARAGE")
    assert next(r for r in alarms if r["tag"] == "AL-G-HEAT")["z"] == ceiling.z0_m
    # A leak sensor lies on the slab, not at the ceiling over the stair it sits under.
    leak = next(record for record in alarms if record["tag"] == "AL-B-WH-LEAK")
    room = next(room for room in catlin_model_ro.rooms if room.tag == "RM-B-STAIR")
    assert leak["mount"] == "floor"
    assert leak["z"] == room_finished_floor_elevation(catlin_model_ro, room)
    # The served body is the resolved one: on the floor, the head's type, its own height.
    assert leak["type"] == "ED-T-LEAK-SNZB05P"
    assert leak["solid"]["z0_m"] == pytest.approx(leak["z"], abs=1e-6)
    assert leak["solid"]["z1_m"] - leak["solid"]["z0_m"] == pytest.approx(0.0216, abs=1e-5)
