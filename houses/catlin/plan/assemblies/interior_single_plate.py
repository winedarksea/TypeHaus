# haus: editable
# Nonbearing partitions: one top plate (IRC R602.5, owner ruling 2026-12-26). Each is its
# two-plate base with the stud layer swapped; a bearing wall stays on the base. A variant
# does not inherit `stc`, so it is restated: plate count does not change the tested build.

from typehaus import (
    Assembly,
    CavityFill,
    FramingSpec,
    Layer,
    LayerFunction,
    PartitionLayout,
    Substitution,
    inch,
    layers,
)

INT_2X4_PARTITION_HALF_SINGLE_PLATE = Assembly(
    tag="INT_2X4_PARTITION_HALF_SINGLE_PLATE",
    variant_of="INT_2X4_PARTITION_HALF",
    substitute=(
        Substitution(
            span=layers("stud", "stud"),
            replacement=(
                Layer(name="stud", material_ref="spf", thickness=inch(3.5),
                      function=LayerFunction.STRUCTURE,
                      framing=FramingSpec(member="2x4", double_top_plate=False)),
            ),
        ),
    ),
    source="INT_2X4_PARTITION_HALF with a single top plate: nonbearing partition, IRC R602.5.",
)

INT_2X4_PARTITION_SINGLE_PLATE = Assembly(
    tag="INT_2X4_PARTITION_SINGLE_PLATE",
    variant_of="INT_2X4_PARTITION",
    substitute=(
        Substitution(
            span=layers("stud", "stud"),
            replacement=(
                Layer(name="stud", material_ref="spf", thickness=inch(3.5),
                      function=LayerFunction.STRUCTURE,
                      framing=FramingSpec(member="2x4", double_top_plate=False)),
            ),
        ),
    ),
    stc=34,
    source="INT_2X4_PARTITION (USG SA924, STC 34) with a single top plate: nonbearing, IRC R602.5.",
)

INT_2X4_RC_SINGLE_PLATE = Assembly(
    tag="INT_2X4_RC_SINGLE_PLATE",
    variant_of="INT_2X4_RC",
    substitute=(
        Substitution(
            span=layers("stud", "stud"),
            replacement=(
                Layer(name="stud", material_ref="spf", thickness=inch(3.5),
                      function=LayerFunction.STRUCTURE,
                      framing=FramingSpec(member="2x4", spacing=inch(16),
                                          double_top_plate=False),
                      cavity=CavityFill(material_ref="fiberglass")),
            ),
        ),
    ),
    stc=48,
    source="INT_2X4_RC (USG/UL U305, STC 48) with a single top plate: nonbearing, IRC R602.5.",
)

INT_2X4_STAGGERED_X_HALF_SINGLE_PLATE = Assembly(
    tag="INT_2X4_STAGGERED_X_HALF_SINGLE_PLATE",
    variant_of="INT_2X4_STAGGERED_X_HALF",
    substitute=(
        Substitution(
            span=layers("staggered-studs", "staggered-studs"),
            replacement=(
                Layer(name="staggered-studs", material_ref="spf", thickness=inch(5.5),
                      function=LayerFunction.STRUCTURE,
                      framing=FramingSpec(member="2x4", spacing=inch(16), plate_member="2x6",
                                          layout=PartitionLayout.STAGGERED,
                                          double_top_plate=False),
                      cavity=CavityFill(material_ref="fiberglass", thickness=inch(3.5))),
            ),
        ),
    ),
    stc=45,
    source="INT_2X4_STAGGERED_X_HALF (STC 45, IR-761 TL-93-208), single top plate, IRC R602.5.",
)

INT_2X6_STAGGERED_PLUMBING_HALF_SINGLE_PLATE = Assembly(
    tag="INT_2X6_STAGGERED_PLUMBING_HALF_SINGLE_PLATE",
    variant_of="INT_2X6_STAGGERED_PLUMBING_HALF",
    substitute=(
        Substitution(
            span=layers("staggered-studs", "staggered-studs"),
            replacement=(
                Layer(name="staggered-studs", material_ref="spf", thickness=inch(5.5),
                      function=LayerFunction.STRUCTURE,
                      framing=FramingSpec(member="2x4", spacing=inch(16), plate_member="2x6",
                                          layout=PartitionLayout.STAGGERED,
                                          double_top_plate=False),
                      cavity=CavityFill(material_ref="fiberglass", thickness=inch(3.5))),
            ),
        ),
    ),
    source="INT_2X6_STAGGERED_PLUMBING_HALF, single top plate: nonbearing wet wall, IRC R602.5.",
)

INT_2X6_PLUMBING_HALF_SINGLE_PLATE = Assembly(
    tag="INT_2X6_PLUMBING_HALF_SINGLE_PLATE",
    variant_of="INT_2X6_PLUMBING_HALF",
    substitute=(
        Substitution(
            span=layers("stud", "stud"),
            replacement=(
                Layer(name="stud", material_ref="spf", thickness=inch(5.5),
                      function=LayerFunction.STRUCTURE,
                      framing=FramingSpec(member="2x6", double_top_plate=False)),
            ),
        ),
    ),
    source="INT_2X6_PLUMBING_HALF with a single top plate: nonbearing wet wall, IRC R602.5.",
)

# W-B-ESS-W: the 5/8 in. 2x6 stack it already had; only the plate changes.
INT_2X6_PARTITION_SINGLE_PLATE = Assembly(
    tag="INT_2X6_PARTITION_SINGLE_PLATE",
    variant_of="INT_2X6_BRG",
    substitute=(
        Substitution(
            span=layers("stud", "stud"),
            replacement=(
                Layer(name="stud", material_ref="spf", thickness=inch(5.5),
                      function=LayerFunction.STRUCTURE,
                      framing=FramingSpec(member="2x6", layout_origin="line",
                                          double_top_plate=False)),
            ),
        ),
    ),
    source="2x6 nonbearing partition, 5/8 in. gypsum each face, single top plate (IRC R602.5).",
)

INT_2X6_PLUMBING_BATT_HALF_SINGLE_PLATE = Assembly(
    tag="INT_2X6_PLUMBING_BATT_HALF_SINGLE_PLATE",
    variant_of="INT_2X6_BRG_PLUMBING_HALF",
    substitute=(
        Substitution(
            span=layers("stud", "stud"),
            replacement=(
                Layer(name="stud", material_ref="spf", thickness=inch(5.5),
                      function=LayerFunction.STRUCTURE,
                      framing=FramingSpec(member="2x6", double_top_plate=False),
                      cavity=CavityFill(material_ref="fiberglass", thickness=inch(5.5))),
            ),
        ),
    ),
    source="Nonbearing 2x6 wet wall with a 5.5 in. fiberglass batt, single top plate (IRC R602.5).",
)

INT_2X6_EXPOSED_PLY_SINGLE_PLATE = Assembly(
    tag="INT_2X6_EXPOSED_PLY_SINGLE_PLATE",
    variant_of="INT_2X6_BRG_EXPOSED_PLY",
    substitute=(
        Substitution(
            span=layers("stud", "stud"),
            replacement=(
                Layer(name="stud", material_ref="spf", thickness=inch(5.5),
                      function=LayerFunction.STRUCTURE,
                      framing=FramingSpec(member="2x6", spacing=inch(16),
                                          sill_gasket=inch(0.0625), layout_origin="line",
                                          double_top_plate=False)),
            ),
        ),
    ),
    source="INT_2X6_BRG_EXPOSED_PLY with a single top plate, where the stair line carries nothing.",
)
