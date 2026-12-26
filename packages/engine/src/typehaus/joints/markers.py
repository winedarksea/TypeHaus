"""Visibility and fallback envelopes for derived connector solids.

Dimensioned product bodies replace these envelopes in ``resolve/connector_geometry``.
The rules still locate products without a geometry record and decide which roles draw.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.hardware.catalog import (
    ROLE_BEAM_HOLD_DOWN,
    ROLE_CONCEALED_FLANGE_HANGER,
    ROLE_EMBEDDED_STRAP_HOLDOWN,
    ROLE_FACE_MOUNT_JOIST_HANGER,
    ROLE_FLOOR_TRUSS_HANGER,
    ROLE_GABLE_END_TIE,
    ROLE_GABLE_PLATE_TIE,
    ROLE_GABLE_TRUSS_ANCHOR,
    ROLE_HURRICANE_TIE,
    ROLE_IJOIST_FACE_MOUNT_HANGER,
    ROLE_IJOIST_ROOF_TIE,
    ROLE_LANDING_EDGE_ANGLE,
    ROLE_LATERAL_TIE_PLATE,
    ROLE_MUDSILL_ANCHOR,
    ROLE_POST_BASE,
    ROLE_POST_BASE_ANCHOR,
    ROLE_RIDGE_PLATE_STRAP,
    ROLE_RIDGE_TIE_STRAP,
    ROLE_SCL_FACE_MOUNT_HANGER,
    ROLE_SILL_ANCHOR_BOLT,
    ROLE_SILL_TIE,
    ROLE_SLOPED_JOIST_HANGER,
    ROLE_STAIR_STRINGER_CONNECTOR,
    ROLE_WALL_TOP_TIE,
)

#: The solid category a non-embedded, non-hanger connector marker is filed under. Matches
#: the authored connector family in ``resolve/accessories.py``, so a derived marker and an
#: authored one read the same in the viewer and under one visibility toggle.
CATEGORY_CONNECTOR = "connector"
#: Cast into or anchored into a pour — the concrete sub's scope, not the framer's.
CATEGORY_CONNECTOR_EMBEDDED = "connector_embedded"
#: A saddle a member sits in, which reads differently from a strap or a tie.
CATEGORY_CONNECTOR_HANGER = "connector_hanger"


@dataclass(frozen=True)
class MarkerRule:
    """One role's marker: drawn or not, and how big in each of its own axes.

    Half-extents are in inches, in the joint's own frame: ``along`` runs with
    ``Joint.axis``, ``across`` crosses it. ``half_h`` is half the prism's height where it is
    a number; ``None`` means the height comes from the joint (a hanger is as deep as the
    member it carries) and :mod:`typehaus.resolve.connector_markers` supplies it.
    ``center_z_offset_in`` moves a fixed-height marker's center from the joint elevation.
    """

    draw: bool
    along_in: float = 1.0
    across_in: float = 0.25
    half_h_in: float | None = 2.25
    #: Moves the marker's vertical center relative to the joint's connection elevation.
    center_z_offset_in: float = 0.0
    category: str = CATEGORY_CONNECTOR


#: Start narrow: the roof ties, the mudsill anchors, the ridge straps, every joist hanger
#: but the floor-truss one, and the embedded holdowns — the families a person asked to see.
#: The rest are located and billed exactly as before and simply not drawn yet.
MARKER_RULES: dict[str, MarkerRule] = {
    # Straddling the plate top. Long in the support's direction, thin across it.
    ROLE_HURRICANE_TIE: MarkerRule(draw=True, along_in=1.00, across_in=0.25, half_h_in=2.25),
    # Up the web stiffener and down the plate, so taller than an H2.5A.
    ROLE_IJOIST_ROOF_TIE: MarkerRule(draw=True, along_in=0.63, across_in=0.03, half_h_in=4.00),
    # Across the sill, coming up out of the pour.
    ROLE_MUDSILL_ANCHOR: MarkerRule(draw=True, along_in=0.75, across_in=0.25, half_h_in=3.00,
                                    category=CATEGORY_CONNECTOR_EMBEDDED),
    # A cast-in 1/2" bolt: round, rises through the sill (the plan marker is a thin prism).
    ROLE_SILL_ANCHOR_BOLT: MarkerRule(draw=True, along_in=0.25, across_in=0.25, half_h_in=4.00,
                                      category=CATEGORY_CONNECTOR_EMBEDDED),
    # A saddle: as deep as the member it carries, so ``half_h_in`` is deferred.
    ROLE_SLOPED_JOIST_HANGER: MarkerRule(draw=True, along_in=1.50, across_in=0.75,
                                         half_h_in=None,
                                         category=CATEGORY_CONNECTOR_HANGER),
    # Beside the stringer's plumb cut, as deep as the stringer head.
    ROLE_STAIR_STRINGER_CONNECTOR: MarkerRule(draw=True, along_in=1.50, across_in=0.75,
                                              half_h_in=None,
                                              category=CATEGORY_CONNECTOR_HANGER),
    # An LSTA24 is two feet of strap over the peak: long, and almost nothing thick.
    ROLE_RIDGE_TIE_STRAP: MarkerRule(draw=True, along_in=12.00, across_in=0.63,
                                     half_h_in=0.25),
    ROLE_RIDGE_PLATE_STRAP: MarkerRule(draw=True, along_in=9.00, across_in=0.63,
                                       half_h_in=0.25),
    # Deep, because most of an STHD is inside the pour and that is the point of seeing it.
    ROLE_EMBEDDED_STRAP_HOLDOWN: MarkerRule(draw=True, along_in=0.75, across_in=0.25,
                                            half_h_in=10.00,
                                            category=CATEGORY_CONNECTOR_EMBEDDED),
    # Drawn: it is roof-level, visible, and the whole point of adding the leg was that
    # nobody could see it was missing. The LS30's marker is centered at the bottom flange
    # of the 11-7/8" TJI, below the wall-top joint elevation.
    ROLE_GABLE_END_TIE: MarkerRule(draw=True, along_in=1.13, across_in=1.69, half_h_in=1.13,
                                  center_z_offset_in=-11.875),
    ROLE_GABLE_PLATE_TIE: MarkerRule(draw=True, along_in=1.13, across_in=1.69, half_h_in=1.13,
                                    center_z_offset_in=-4.5),
    # An LTP4 flat across the chord and the plate, sized as the band's LTP4.
    ROLE_GABLE_TRUSS_ANCHOR: MarkerRule(draw=True, along_in=1.50, across_in=0.25,
                                        half_h_in=1.50),
    ROLE_FACE_MOUNT_JOIST_HANGER: MarkerRule(draw=True, along_in=1.50, across_in=0.75,
                                             half_h_in=None,
                                             category=CATEGORY_CONNECTOR_HANGER),
    ROLE_IJOIST_FACE_MOUNT_HANGER: MarkerRule(draw=True, along_in=1.50, across_in=0.75,
                                              half_h_in=None,
                                              category=CATEGORY_CONNECTOR_HANGER),
    ROLE_SCL_FACE_MOUNT_HANGER: MarkerRule(draw=True, along_in=1.50, across_in=0.75,
                                           half_h_in=None,
                                           category=CATEGORY_CONNECTOR_HANGER),
    ROLE_FLOOR_TRUSS_HANGER: MarkerRule(draw=True, along_in=1.50, across_in=0.75,
                                        half_h_in=None,
                                        category=CATEGORY_CONNECTOR_HANGER),
    ROLE_CONCEALED_FLANGE_HANGER: MarkerRule(draw=True, along_in=0.75, across_in=0.75,
                                             half_h_in=None,
                                             category=CATEGORY_CONNECTOR_HANGER),
    # Up the corner on the rim, from its soffit: 7" of L70 on a 7 1/4" board.
    ROLE_LANDING_EDGE_ANGLE: MarkerRule(draw=True, along_in=0.69, across_in=1.19, half_h_in=3.5,
                                        center_z_offset_in=3.63),
    ROLE_LATERAL_TIE_PLATE: MarkerRule(draw=True, along_in=1.50, across_in=0.25,
                                       half_h_in=1.50),
    ROLE_POST_BASE: MarkerRule(draw=True, along_in=2.75, across_in=2.75, half_h_in=1.50),
    # Drawn: a cast-in bolt is set wet, so the concrete sub has to see it before the pour.
    ROLE_POST_BASE_ANCHOR: MarkerRule(draw=True, along_in=0.31, across_in=0.31,
                                      half_h_in=4.00,
                                      category=CATEGORY_CONNECTOR_EMBEDDED),
    # Minn. R. 1309.0404 A35Zs: an L up the rim (or truss) face and flat on the sill.
    ROLE_SILL_TIE: MarkerRule(draw=True, along_in=0.72, across_in=1.13, half_h_in=1.13,
                              center_z_offset_in=2.63),
    ROLE_WALL_TOP_TIE: MarkerRule(draw=True, along_in=0.72, across_in=1.13, half_h_in=1.13,
                                  center_z_offset_in=1.13),
    ROLE_BEAM_HOLD_DOWN: MarkerRule(draw=False, along_in=0.63, across_in=0.25, half_h_in=6.00),
}
