# haus: editable
# Catlin WashTower receptor and its independently vented sanitary branch.

from typehaus import DrainCleanout, PipeRun, PipeSystem, inch, pt

# Elevations are main-storey datum relative. Finished tile is 1 1/32" above that datum.
# The drain box is recessed between studs. Below it, the trap is in a service pocket
# at the laundry face to get past the closet-side stud at x=138" and its backing.
# The unmodelled trap fitting bridges the end of the barrel and the start of the arm.
MAIN_LAUNDRY_DWV = [
    PipeRun(uid="P8A9ADNE6N", tag="PR-M-WASH-STANDPIPE", system=PipeSystem.DRAIN,
            path=(pt(inch(133.25), inch(216.75)), pt(inch(133.25), inch(216.75)),
                  pt(inch(133.25), inch(220)), pt(inch(133.25), inch(220))),
            elevations=(inch(37.03125), inch(26), inch(23), inch(16.25)),
            diameter=inch(2), material="pvc"),
    # Offset above the closet backing to pass the suite WC drain on its west side.
    # In the upper floor truss bay, join the laundry sink's dry vent above both rims.
    PipeRun(uid="Z4WH2AMGT7", tag="PR-M-WASH-VENT", system=PipeSystem.VENT,
            path=(pt(inch(143.625), inch(216.625)), pt(inch(143.625), inch(216.625)),
                  pt(inch(140.75), inch(217.5)), pt(inch(140.75), inch(217.5)),
                  pt(inch(140.75), inch(217.5)), pt(inch(124), inch(217.5))),
            elevations=(inch(13.88), inch(99), inch(103), inch(107),
                        inch(115.625), inch(115.85)),
            wall_refs=("W-M-CLN", "W-M-CLN", "W-M-CLN", None, None),
            diameter=inch(1.5), material="pvc",
            serves=("FX-M-LAUNDRY",)),
    DrainCleanout(uid="GY0KWQ6WXR", tag="CO-M-WASH", pipe_ref="PR-B-WASH-DRAIN",
                  position=pt(inch(140.25), inch(220)), fitting_elevation=inch(14.01),
                  cap_position=pt(inch(140.25), inch(221.625)), cap_elevation=inch(15.635),
                  access="wall", wall_ref="W-M-CLN",
                  clear_width=inch(18), clear_depth=inch(18)),
]

BASEMENT_LAUNDRY_DWV = [
    # The arm turns into W-M-CLN for its dry vent and deck drop. An offset under the
    # deck clears the wall below. Run high over the ERV ducts, then drop into the
    # furnace room west of them to reach the collector wye.
    # These elevations are basement-relative so the branch prints on its plumbing plan.
    PipeRun(uid="CBPD06AAAA", tag="PR-B-WASH-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(139.5), inch(220)), pt(inch(140.25), inch(220)),
                  pt(inch(143.625), inch(216.625)), pt(inch(143.625), inch(216.625)),
                  pt(inch(143.625), inch(219.5)), pt(inch(143.625), inch(219.5)),
                  pt(inch(94), inch(219.5)), pt(inch(94), inch(219.5)),
                  pt(inch(76), inch(219.5)), pt(inch(72), inch(215.5))),
            elevations=(inch(123.46875), inch(123.4475), inch(123.3175), inch(108.6875),
                        inch(105.8125), inch(100.1375), inch(98.8125), inch(87.0375),
                        inch(86.5375), inch(86.3125)),
            diameter=inch(2), material="pvc", serves=("FX-M-LAUNDRY",)),
]
