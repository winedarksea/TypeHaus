# haus: editable
# Catlin WashTower receptor and its independently vented sanitary branch.

from typehaus import DrainCleanout, PipeRun, PipeSystem, inch, pt

# Elevations are main-storey datum relative. Finished tile is 1 1/32" above that datum.
# Everything stands in W-M-CLN's 122 3/4"..129 1/4" stud bay, west of the tower, so nothing is behind
# the machine (notes/pocket_door_at_laundry.md). The P-trap lies diagonally between the barrel and the
# arm: inlet in the wall, outlet in the 4" strip between tub and tower. The trap is not modelled.
MAIN_LAUNDRY_DWV = [
    PipeRun(uid="P8A9ADNE6N", tag="PR-M-WASH-STANDPIPE", system=PipeSystem.DRAIN,
            path=(pt(inch(124.9), inch(217.4)), pt(inch(124.9), inch(217.4))),
            elevations=(inch(37.03125), inch(15)),
            diameter=inch(2), material="pvc"),
    # Plumb to the upper floor's truss bay, then west onto the tub's dry vent, above both rims.
    PipeRun(uid="Z4WH2AMGT7", tag="PR-M-WASH-VENT", system=PipeSystem.VENT,
            path=(pt(inch(127.9), inch(216)), pt(inch(127.9), inch(216)),
                  pt(inch(127.9), inch(216)), pt(inch(119.9), inch(216))),
            elevations=(inch(16.9125), inch(107), inch(115.8), inch(115.9)),
            wall_refs=("W-M-CLN", None, None),
            diameter=inch(1.5), material="pvc",
            serves=("FX-M-LAUNDRY",)),
    # The vent tee is a double one: its closet port, straight behind the arm, is the cleanout, capped
    # behind a plate in RM-M-CLOSET under the wire shelf. Neither the tower nor the tub moves for it.
    DrainCleanout(uid="GY0KWQ6WXR", tag="CO-M-WASH", pipe_ref="PR-B-WASH-DRAIN",
                  position=pt(inch(127.9), inch(217)), fitting_elevation=inch(16.96),
                  cap_position=pt(inch(127.9), inch(212.25)), cap_elevation=inch(16.96),
                  access="wall", wall_ref="W-M-CLN",
                  clear_width=inch(18), clear_depth=inch(18)),
]

BASEMENT_LAUNDRY_DWV = [
    # The arm runs straight into W-M-CLN for its dry vent and deck drop. An offset under the
    # deck clears the wall below. Run high over the ERV ducts, then drop into the
    # workshop west of them to reach the collector wye.
    # These elevations are basement-relative so the branch prints on its plumbing plan.
    PipeRun(uid="CBPD06AAAA", tag="PR-B-WASH-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(127.9), inch(220.3)),
                  pt(inch(127.9), inch(216)), pt(inch(127.9), inch(216)),
                  pt(inch(124.4), inch(219.5)), pt(inch(124.4), inch(219.5)),
                  pt(inch(94), inch(219.5)), pt(inch(94), inch(219.5)),
                  pt(inch(76), inch(219.5)), pt(inch(72), inch(215.5))),
            elevations=(inch(126.46875), inch(126.35), inch(108.6875),
                        inch(103.7375), inch(99.6245), inch(98.8125), inch(87.0375),
                        inch(86.5375), inch(86.3125)),
            diameter=inch(2), material="pvc", serves=("FX-M-LAUNDRY",)),
]
