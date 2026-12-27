# haus: editable
# Catlin MEP — vent risers from a trap arm's tee up to the overhead vent header.
#
# The headers in plan/mep_venting.py ran over the fixtures with nothing coming down to the
# drain (C6-E7, 2026-11-01): a vent that never meets its drain vents nothing.
# `mep.trap_arm_length` walks each arm in 3D to the first tee and is the check these
# feed; fixtures still listed there as unconnected are the open vent work.
#
# FILED ON ``main`` (datum 0'-0"), like SECOND_DRAINS, so every elevation is project-absolute
# and reads straight against the drains it tees off.

from typehaus import PipeRun, PipeSystem, ft, inch, pt

VENT_TEES = [
    # RM-A-STUBATH's water closet: a sanitary tee at the top of PR-A-STUBATH-DRAIN's drop in
    # W-S-DC2 / W-A-STU-W: a tee on the arm's 1/8 bend at (9'-9", 19'-5 1/2"), up the wet
    # wall's east half beside PR-A-BAR-LAV-HW, and 1 1/2" west onto PR-A-BAR-VENT's
    # horizontal at 3'-5 5/8" over the attic floor. Arm ~23". 1 1/2" is UPC 904.1's half of
    # the 3" drain; a 2" does not pass the hot line in this cavity.
    PipeRun(uid="H6YX0DPRXC", tag="PR-A-STUBATH-WC-VENT", system=PipeSystem.VENT,
            path=(pt(inch(117), inch(233.5)), pt(inch(117), inch(233.5)),
                  pt(inch(115.5), inch(233.5))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(231.555), inch(283.0), inch(283.55)),
            serves=("FX-A-STUBATH-WC",)),
    # RM-A-STUBATH's shower: plumb from a sanitary tee on its drain at (17'-11", 20'-7 5/8") —
    # the top of a drop in W-A-C2M's cavity, 20 3/8" east of the pan in the joist bay (the riser
    # cannot go north: hall trimmer, pan and room), then 20" along the cavity and 20" west in
    # W-A-HALL-S onto SH-VENT's low end.
    PipeRun(uid="S9JKFZ4JRT", tag="PR-A-STUBATH-SH-TEE", system=PipeSystem.VENT,
            path=(pt(inch(215), inch(247.625)), pt(inch(215), inch(247.625)),
                  pt(inch(215), inch(268)), pt(inch(194.625), inch(268))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(236.55), inch(279.5), inch(280.25), inch(281)),
            serves=("FX-A-STUBATH-SH",)),
    # RM-S-SUITEBATH: three individual vents in W-S-SN3, each plumb off its arm's crown
    # (905.2), ending on PR-S-SUITEBATH-VENT's in-wall leg at ~+17'-10" (FO-A-HALL's trimmer
    # pair fills FS-ATTIC over the wall east of x=10'-0", so nothing rises there).
    # WC: off the collector's leg under the wall at x=12'-8", up the south half of the cavity,
    # stepping to the axis under the grab-bar backing, and back 1" on a 1/16 bend at the top.
    PipeRun(uid="696MGSWX4F", tag="PR-S-SUITEBATH-WC-VENT", system=PipeSystem.VENT,
            path=(pt(inch(152), inch(266.25)), pt(inch(152), inch(266.25)), pt(inch(152), inch(268)),
                  pt(inch(152), inch(268)), pt(inch(152), inch(267))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(116.8), inch(150.5), inch(152.6), inch(212.496), inch(214.91)),
            serves=("FX-S-SUITEBATH-WC",)),
    # Lavatory: off the arm's tee in W-S-C2C, 5 1/2" south on a 45 past
    # ED-S-SUITEBATH-MIRROR's box, plumb to 7'-2 1/4" AFF (over the mirror backing), north in
    # C2C's cavity and west in W-S-SN3's to PR-S-SUITEBATH-VENT's east end.
    PipeRun(uid="PTQ78SF3NE", tag="PR-S-SUITEBATH-LAV-VENT", system=PipeSystem.VENT,
            path=(pt(inch(215.75), inch(234.5)), pt(inch(215.75), inch(234.5)), pt(inch(215.75), inch(229)),
                  pt(inch(215.75), inch(229)), pt(inch(215.75), inch(267)), pt(inch(185.5), inch(267)),
                  pt(inch(185.5), inch(267))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(141.4375), inch(176), inch(181.5), inch(207), inch(208.2), inch(209),
                        inch(213.8)),
            serves=("FX-S-SUITEBATH-LAV",)),
    # Tub-shower (2026-12-26): off the arm's leg under W-S-SN3, plumb up the cavity at
    # x=11'-7 1/2", and 1" over on a rolled 1/16 bend onto PR-S-SUITEBATH-VENT.
    PipeRun(uid="3N5Q44A8PA", tag="PR-S-SUITEBATH-TUB-VENT", system=PipeSystem.VENT,
            path=(pt(inch(139.5), inch(266.25)), pt(inch(139.5), inch(266.25)), pt(inch(140.161), inch(267))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(116.32), inch(212.886), inch(215.3)),
            serves=("FX-S-SUITEBATH-TUBSH",)),
    # RM-S-VANITY: the stack vent. The double vanity's arm drops into PR-M-S-BATH1-DRAIN at
    # (5'-0", 26'-8") from a sanitary tee at the TOP of that drop (140.38", 1.12" under LAV1's
    # weir, inside the 1 1/2" arm diameter). The vent leaves it on a 45 deg leg 1 1/4" north
    # (the lavatory supplies cross x=60": hot y=319.1" at 150", cold 318.75" at 148.3") and rises plumb in
    # W-S-BD-N's cavity past rim+6" (172") to PR-S-BATH1-VENT's corner. Arms: LAV2 13",
    # LAV1 ~40" against 42".
    PipeRun(uid="AVXXWYAS1N", tag="PR-S-VANITY-VENT", system=PipeSystem.VENT,
            path=(pt(inch(60), inch(320)), pt(inch(60), inch(321.25)),
                  pt(inch(60), inch(321.25)), pt(inch(60), inch(320))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(140.38), inch(141.7), inch(231.25), inch(231.3)),
            serves=("FX-S-VANITY-LAV1", "FX-S-VANITY-LAV2")),
    # RM-S-BATH1's lavatory: a sanitary tee at the top of its drop, 3 1/4" (>= 2 x 1 1/2") from
    # the drain point where the arm turns south in W-S-BA-E1B. It rises plumb at x=120" past the
    # lav's rim+6" (172"), clear of the 212" hot, then steps 1 3/4" west (the hot crosses
    # y=374.5" at x=120" and 212") and onto PR-S-BATH1-VENT's end. At y=374.5", midway between
    # the two angle stops (y 371.5" / 377.5"); at y=31'-1" it ran through PA-S-BATH1-LAV-CW.
    PipeRun(uid="4HVPN3BWQG", tag="PR-S-BATH1-LAV-VENT", system=PipeSystem.VENT,
            path=(pt(inch(120), inch(374.5)), pt(inch(120), inch(374.5)),
                  pt(inch(118.25), inch(374.5)), pt(inch(118.25), inch(374.5)),
                  # 2026-11-06: lands on the stack's bay run, which now ends here, 2.3" higher.
                  pt(inch(116.4), inch(372))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(141.43), inch(173.0), inch(176.0), inch(233.1), inch(233.2)),
            serves=("FX-S-BATH1-LAV",)),
    # RM-S-BATH1's WC: plumb from the sanitary tee that ends its arm in W-S-BD-N's cavity
    # (20.28", 320.5", 115.5"; arm 56"). A 45 deg+ leg moves it 3/4" north off the drop, clear
    # of the vanity's hot (y=318.4") and the LAV1 drain, and it rises past rim+6" (157") to
    # 231", then east 19 3/4" onto PR-S-BATH1-VENT's corner at x=40".
    PipeRun(uid="HJDACC7GS7", tag="PR-S-BATH1-WC-VENT", system=PipeSystem.VENT,
            path=(pt(inch(20.278), inch(320.5)), pt(inch(20.278), inch(321.25)),
                  pt(inch(20.278), inch(321.25)), pt(inch(40), inch(320))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(115.5), inch(116.4), inch(231.0), inch(231.5)),
            serves=("FX-S-BATH1-WC",)),
    # RM-S-BATH1's tub-shower: plumb from the sanitary tee at the top of its drop (38",
    # 409.5", 116.75") up W-S-CH-W's cavity past the rim+6" (211"), east onto the x=40" lane
    # and south to PR-S-BATH1-VENT's corner at (40", 372").
    PipeRun(uid="S57D33HC70", tag="PR-S-BATH1-SH-VENT", system=PipeSystem.VENT,
            path=(pt(inch(38), inch(409.5)), pt(inch(38), inch(409.5)),
                  pt(inch(40), inch(409.5)), pt(inch(40), inch(372))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(116.75), inch(231.0), inch(231.1), inch(233.2)),
            serves=("FX-S-BATH1-SH",)),
    # RM-M-BATH1's wall-hung WC: the DuoFit carrier's own vent outlet, straight up W-M-HS1
    # from the fitting, 3 1/2" east on a 45 past the carrier bay's middle cripple, then on up to
    # PR-M-BATH2-LAV-VENT's horizontal at 7'-5 1/8", 1" south on a 1/16 bend (6"+ over every rim
    # it serves). Common vent to the x=4'-10" riser: sink 1 + WC 3 + powder lav 1 = 5 DFU,
    # inside a 1 1/2" vent's 8 (MN 4714 Table 703.2). Arm 0".
    PipeRun(uid="28G1YA8JD0", tag="PR-M-BATH1-WC-VENT", system=PipeSystem.VENT,
            path=(pt(inch(24.5), inch(268)), pt(inch(24.5), inch(268)), pt(inch(28), inch(268)),
                  pt(inch(28), inch(268)), pt(inch(28), inch(267))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(0.95), inch(38), inch(41.5), inch(86.772), inch(89.186)),
            serves=("FX-M-BATH1-WC",)),
    # RM-M-BATH2's WC: a 45 wye on the closet drop 16" under the flange (2 1/2" over
    # CO-B-WC2-HEAD's fitting), north under joists 16/17 and the seam joist at -13 1/2" — between
    # the ceiling plane and PR-B-WC1-DRAIN's crown — then up W-M-HS1 at x=3'-7", east of
    # BATH1's DuoFit carrier, onto PR-M-BATH2-LAV-VENT's header (1" south on a 1/16 bend). 1 1/2" (half the 3" drain)
    # because that 2" band has no room for a 2". MN 905.3 is NOT met: no 45-degree path from
    # the bend clears three joists, so the level leg sits below the rim (DESIGN-LOG).
    PipeRun(uid="TE1ZQ3VJ98", tag="PR-M-BATH2-WC-VENT", system=PipeSystem.VENT,
            path=(pt(inch(42), inch(252.24)), pt(inch(42), inch(253.22)),
                  pt(inch(43), inch(268)), pt(inch(43), inch(268)), pt(inch(43), inch(267))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(-14.5), inch(-13.5), inch(-13.45), inch(86.934), inch(89.348)),
            serves=("FX-M-BATH2-WC",)),
    # RM-M-BATH2's shower: a sanitary tee at the top of PR-B-SH2-DRAIN's drop under W-M-BA2E2
    # (8'-2", 15'-0 1/2"), 1/2" under the 3" under-floor weir; plumb in the cavity between the
    # face backings to 115.4", over DU-M-ERV-R-SUITEBATH's y=16'-4" leg, then north onto
    # PR-M-BATH2-TUB-VENT's riser. Arm 24".
    PipeRun(uid="F7XXC9XDK5", tag="PR-M-BATH2-SH-VENT", system=PipeSystem.VENT,
            # 2026-11-06: east 5 1/2" in the bay and north across the 192" truss in the R1 chase.
            path=(pt(inch(98), inch(180.5)), pt(inch(98), inch(180.5)),
                  pt(inch(103.5), inch(180.5)), pt(inch(103.5), inch(204))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(-3.5), inch(115.4), inch(115.45), inch(115.5)),
            serves=("FX-M-BATH2-SH",)),
    # RM-M-BATH2's tub: a sanitary tee at the top of PR-B-TUB2-DRAIN's drop, under W-M-BA2E2
    # at (8'-2", 16'-4") in the 16'-1 1/4"..17'-2 3/4" bay, which has no partition block (the
    # next bay's x=8'-1" block shuts every station there). Plumb in the cavity south of the
    # closet's service opening, then a 45 offset 8" north above it (bored through its south king,
    # clear of DU-M-ERV-R-SUITEBATH at y=16'-4") and up onto PR-M-BATH2-VENT's first leg.
    PipeRun(uid="R0C3TZ3120", tag="PR-M-BATH2-TUB-VENT", system=PipeSystem.VENT,
            path=(pt(inch(98), inch(196)), pt(inch(98), inch(196)), pt(inch(98), inch(204)),
                  pt(inch(98), inch(204))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(-3.5), inch(60), inch(68), inch(112.5)),
            serves=("FX-M-BATH2-TUB",)),
    # RM-M-LAUNDRY's sink: a sanitary tee at the TOP of its drop, where the waste crosses the
    # floor (the trap is the cabinet's). The vent leaves at 52 degrees into W-M-CLN's bay
    # between stud-002 and stud-003 (4" west 2026-12-26: the next bay is the washer's), rises
    # plumb at (9'-11 7/8", 18'-1 1/2") and jogs onto y=18'-0" at the ceiling onto
    # PR-M-BATH2-VENT. Arm 0".
    PipeRun(uid="BQEVC68G5T", tag="PR-M-LSINK-VENT", system=PipeSystem.VENT,
            path=(pt(inch(112), ft(18, 10.625)), pt(inch(119.9), inch(217.5)),
                  pt(inch(119.9), inch(217.5)), pt(inch(119.9), inch(216)),
                  pt(inch(103.5), inch(216))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(0), inch(15.5), inch(115.85), inch(115.9), inch(116)),
            serves=("FX-M-LAUNDRY-SINK",)),
    # RM-B-BATH's lavatory (elevations main-relative, basement +109 7/16"): the sanitary tee in
    # W-B-SA-N's 121 1/4"-133 1/4" bay at the stub, plumb onto PR-B-SAUNA-VENT's header over
    # the wall. Arm 3 1/4".
    PipeRun(uid="MFDV1SAVZT", tag="PR-B-BATH-LAV-VENT", system=PipeSystem.VENT,
            path=(pt(inch(131.6), inch(96.75)), pt(inch(131.6), inch(96.75))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(-89.4475), inch(-17.7462)),
            serves=("FX-B-BATH-LAV",)),
    # RM-B-BATH's water closet: a tee on PR-B-SAUNA-DRAIN 2 1/4" downstream of its arm (a 26"
    # arm against Table 1002.2's 72"), plumb in W-B-SA-N's 150 3/4"-165 1/4" bay, onto the
    # same header.
    PipeRun(uid="KBNJYZPWCZ", tag="PR-B-BATH-WC-VENT", system=PipeSystem.VENT,
            path=(pt(inch(158.25), inch(96.75)), pt(inch(158.25), inch(96.75))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(-117.8375), inch(-18.0284)),
            serves=("FX-B-BATH-WC",)),
]
