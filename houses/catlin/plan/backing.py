# haus: editable
# In-wall backing — the bands a finish trade fastens into.
#
# `# haus: editable` is REQUIRED: a band is UI-movable, and a WallBacking edited in the editor
# against a file without this marker is silently dropped on write-back.
#
# ** BACKING FOLLOWS A DESIGNATED BODY ** (owner, 2026-10-10; it was "wherever a screw
# *might* land" until then, see DESIGN-LOG.md). A band stands behind something the model
# hangs, stands or rails against the wall — a cabinet, wardrobe, mirror, rod, shelf, peg,
# access panel, hydrant, plant stand or handrail — and a grab-bar course only where a tub,
# shower or WC stands (plan/backing_wet.py). Each run is trimmed to whole stud bays around
# what it serves, ends on stud faces, and goes full length only when it would cover most of
# the wall anyway. A future hang is not a body; it gets its blocking when it gets a model. One
# exception, by the owner (2026-12-26): the child gate at the water heater's niche.
#
# ** WHY THESE ARE ELEMENTS AND NOT `FramingSpec.blocking_heights`. ** That field emits a flat
# course between studs for every wall of an assembly, so backing one wet wall would mean
# cloning `INT_2X6_STAGGERED_PLUMBING` and re-running its Glaser gate, its energy table and
# truss_wall_opening_support against an unreviewed tag, to bill forty board feet.
# `plan/furniture_types.py` reached that dead end and wrote it down. A band is also the wrong
# shape for that field: a course is 1 1/2" tall for a whole wall, and what a trade needs is a
# run at a stated height across the studs, not between them.
#
# ** NOTHING HERE IS CODE, WITH ONE EXCEPTION. ** ADA does not reach a private residence, the
# IRC sets no grab-bar load, and the 250 lb figure everyone quotes is IBC 1607.7 — whose
# one- and two-family exception drops it back to the handrail case. The exception is IRC
# **Table R301.5**'s 200 lb concentrated load on a handrail or guard, adopted by Minnesota via
# Minn. Rules ch. 1309, which prescribes the load and no attachment detail at all. The
# grab-bar geometry below is borrowed from California's CRC R328.1.1 — 2x8 nominal minimum,
# 32" to 39 1/4" above the floor, flush with the framing — which is the best-written version of
# this requirement in any US code and is a house's choice to adopt, not the engine's to impose.
# `advisory.wall_backing_present` grades all of it ADVISORY for exactly that reason.
#
# Not fireblocking. IRC R302.11 is a draft stop that fills the cavity; this is a fastening
# target laid flat on the stud face. An 8' wall triggers no horizontal fireblock at all.
#
# Elevations are above the wall's framing base (an opening's sill datum). `Mount.elevation`
# is off the FINISHED floor, 3/4"-1 1/2" higher (22" in the garage, on its stem); the dialect
# forbids arithmetic, so every one is a literal.

from typehaus import WallBacking, ft, inch


# --- the kitchen ------------------------------------------------------------------------
#
# 2x8 flat, not plywood: a wall cabinet hangs on a rail screwed through the back at the top
# and bottom of the carcass, and each of those is one line, not a field. The band's bottom
# sits 2" under the cabinet's own elevation so the bottom rail lands inside it with room for
# a shim; a 42"-tall box's TOP rail lands in the next band up, which is why 54" and 96" both
# get one and the run between them does not.
#
# W-M-E1 has no 53 1/2" upper since FURN-M-KIT-WN3 was deleted (2026-10-03), so its
# BK-M-E1-LOW band went with it.
#
# ** THE SCHEME MOVED WITH THE 2026-09-29 FINISHED-CEILING CORRECTION. ** Counter uppers
# now start at 53 1/2", their top course at 83 1/2", and the over-cold boxes at 73 1/2".
# The east hung frame's stock courses start at 56" and 86"; the living-room rods are retired.
#
# A 2x8 laid flat is 7 1/4", so one band covers a spread of hangs.
#
# ** W-M-E1's BANDS FOLLOW THEIR BODIES (2026-10-10). ** The upper bands start at the pantry's
# south stud face, 272 3/4" (S2 starts at 271 3/8"), not at 20'-0": the 31" south of it is
# living room. The 82" course is BK-M-E1-STACKER behind the pantry stackers (the living-room
# rod run went with the rods, 2026-10-29) — and the 64" course is the hood's three bays
# plus BK-M-E1-MANTEL; 8 ft and 19 ft of open wall separate the two pairs.
# BK-M-E1-MIXER stays full length: the SEKTION base rail runs from the slat partition north.

# --- closet rods and shelves ------------------------------------------------------------
#
# 66" is the single-rod height, and a rod is the one item on this list that is loaded in
# shear by a person pulling down on a coat rather than by dead weight.

# --- plumbing access panels -------------------------------------------------------------
#
# A panel frame screws to the wall the same way anything else does, and all four of these
# sit BELOW the grab-bar course's 32" bottom edge — the tub and shower valve bodies they open
# onto are down at the deck, not up at the bar line. Each band fills the bays its panel spans.

# --- handrail brackets --------------------------------------------------------------------
#
# ST-G-SERVICE's handrail RL-G-SERVICE is wall-mounted on W-G-W since 2026-09-11
# (plan/storeys/garage.py). A bracket takes IRC Table R301.5's 200 lb in any direction, and
# a 2x6 stud bay at 24" o.c. has a stud where the framer put one, not where the bracket
# lands. The rail ends in two wall returns (EZA400 end plates) with one EZA200 bracket
# between (`post_spacing=38.5"`); none lands on a stud, so each gets a 2x12 laid flat, cut to
# FILL THE BAY, both ends nailed. Elevations are over the sill datum (-12" absolute), each
# band centred on the resolved hardware (2026-11-19):
#
#  * TOP, y=43'-10 7/8": stud-012..stud-011 bay, 15 5/8" clear. End plate centre +48.8".
#  * MID, y=45'-8 1/2": stud-011..stud-010 bay, under WIN-G-S1's rough sill (+40 1/2"),
#    which it butts. Bracket +32.9"..+35.9".
#  * FOOT, y=47'-6 1/8": stud-010..stud-009 bay, 22 1/2" clear. End plate centre +23.0".
#
# Move the rail path or its height and move all three. 11 1/4" tall
# (`integrity.wall_backing_ref` holds `height` to the profile).

# The groups above, filed on the storey each wall stands on: `PlanModel` keys elements
# by storey, so a band cannot ride in a list that mixes them.

BASEMENT_BACKING = [
    # The west theatre rod's three brackets need wood through the furred finish.
    # Run to the wall's end packs so the band ends have a fastening target.
    WallBacking(uid="THHUNT0003", tag="BK-B-PLAY-TAPESTRY-ROD", wall_ref="W-B-CN", face="right",
                elevation=inch(70), datum="finished-floor", height=inch(5.5), profile="2x6",
                material_ref="spf", purpose="west theatre tapestry rod brackets at 74 1/2 in. AFF"),
    # RL-M-HANDRAIL-E's returns and mid bracket all fall between studs; the mid bracket must
    # stay near midspan for the tube's 39.4" support limit (R301.5).
    WallBacking(uid="E852RSA8VB", tag="BK-B-CN-HANDRAIL-LOW", wall_ref="W-B-CN", face="left",
                start=inch(43.375), length=inch(14.5),
                elevation=inch(40.5), datum="finished-floor", height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="RL-M-HANDRAIL-E lower wall return"),
    WallBacking(uid="667BNX5NSZ", tag="BK-B-CN-HANDRAIL-MID", wall_ref="W-B-CN", face="left",
                start=inch(75.375), length=inch(14.5),
                elevation=inch(61), datum="finished-floor", height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="RL-M-HANDRAIL-E mid bracket"),
    WallBacking(uid="MNEV9JDM5P", tag="BK-B-CN-HANDRAIL-HIGH", wall_ref="W-B-CN", face="left",
                start=inch(107.375), length=inch(14.5),
                elevation=inch(84), datum="finished-floor", height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="RL-M-HANDRAIL-E upper wall return"),
    # A future child gate across the water heater's niche: the last stud bay each side of the
    # mouth, stud face to stud face. Starts at 8" to clear the cold line leaving W-B-BA-E at 5".
    WallBacking(uid="GFQK45MTWW", tag="BK-B-STR2-GATE", wall_ref="W-B-STR2", face="left",
                start=inch(30.125), length=inch(14.5),
                elevation=inch(8), datum="finished-floor", height=inch(30), profile="0.75x30.0",
                material_ref="struct-1-plywood", purpose="future child gate"),
    WallBacking(uid="E02HGEZ3KP", tag="BK-B-BA-E-GATE", wall_ref="W-B-BA-E", face="right",
                start=inch(32.75), length=inch(11.125),
                elevation=inch(8), datum="finished-floor", height=inch(30), profile="0.75x30.0",
                material_ref="struct-1-plywood", purpose="future child gate"),
]

MAIN_BACKING = [
    # Frame brackets fasten near the cabinet tops.
    WallBacking(uid="ZCGDP5VDX9", tag="BK-M-N1-KIT-TOP", wall_ref="W-M-N1",
                elevation=inch(99.5), height=inch(5.5), profile="2x6",
                material_ref="spf", purpose="stock kitchen upper top brackets; diagonal corner north leg"),
    # Starts at the pantry's north stud face: BK-M-E1-PANTRY-TOP backs the stacker tops.
    WallBacking(uid="N4B7RPNY55", tag="BK-M-E1-KIT-TOP", wall_ref="W-M-E1",
                start=inch(319.25), length=inch(112.75),
                elevation=inch(99.5), height=inch(5.5), profile="2x6",
                material_ref="spf", purpose="stock garage frame top restraint"),
    WallBacking(uid="PT15STOCK1", tag="BK-M-E1-PANTRY-TOP", wall_ref="W-M-E1",
                start=inch(272.75), length=inch(46.5),
                elevation=inch(98), height=inch(3.5), profile="2x4",
                material_ref="spf", purpose="stock pantry top frame suspension rail (101-inch tops)"),
    WallBacking(uid="EA1DMVPCVN", tag="BK-M-N1-CORNER", wall_ref="W-M-N1", length=inch(32.75),
                elevation=inch(72), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="diagonal corner upper north leg at 73 1/2 inches"),
    WallBacking(uid="TR3XTCCY65", tag="BK-M-N1-SINK", wall_ref="W-M-N1",
                elevation=inch(25), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="wall-mounted kitchen sink"),
    # WE5 and WE1 either side of WIN-M-KITCH; the window's framing breaks the run between.
    WallBacking(uid="EPCM53YC2B", tag="BK-M-N1-LOW", wall_ref="W-M-N1",
                start=inch(32.75), length=inch(104.25),
                elevation=inch(51), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="upper cabinet bottom rail (53 in.)"),
    WallBacking(uid="PVJ3823KWR", tag="BK-M-N1-HIGH", wall_ref="W-M-N1",
                elevation=inch(81.5), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="stacker course rail (83 1/2 in.)"),
    WallBacking(uid="GBHV48GS1S", tag="BK-M-E1-MID", wall_ref="W-M-E1",
                start=inch(352.75), length=inch(46.5),
                elevation=inch(64), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="APPL-M-HOOD (66 in.)"),
    WallBacking(uid="FFXNC9F05Z", tag="BK-M-E1-MANTEL", wall_ref="W-M-E1",
                start=inch(64.5), length=inch(47),
                elevation=inch(64), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="FURN-M-FIRE-MANTEL (64 in.)"),
    # Retained for the adjacent diagonal corner and WN2, independently of the garage.
    WallBacking(uid="Z31Y1280S2", tag="BK-M-E1-GARAGE", wall_ref="W-M-E1",
                start=inch(320.75), length=inch(111.25),
                elevation=inch(74), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="kitchen upper lower restraint (73 1/2 in.)"),
    WallBacking(uid="QGPJ6QRH9R", tag="BK-M-E1-MIXER-CAP", wall_ref="W-M-E1",
                start=inch(320.75), length=inch(32),
                elevation=inch(54), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="hung base frame bottom back-rail fixing at 56 in. AFF"),
    WallBacking(uid="A0K3GFYRYY", tag="BK-M-E1-MIXER-UPPER", wall_ref="W-M-E1",
                start=inch(320.75), length=inch(32),
                elevation=inch(82), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="stock garage upper top rail and stacker lower restraint at 86 in. AFF"),
    WallBacking(uid="KC1M7649AZ", tag="BK-M-E1-STACKER", wall_ref="W-M-E1",
                start=inch(272.75), length=inch(46.5),
                elevation=inch(82), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="FURN-M-KIT-PANTRY-S1/S2-ST lower restraint and high-frame top rail (86 in.)"),
    # ** HOSTING SURFACED THESE, 2026-09-25. ** Until the wall-mounted bodies were hosted on
    # their faces, `advisory.wall_backing_present` could not square them onto a wall and
    # said UNKNOWN; hosted, it names the wall and there was nothing behind them.
    # Curtain-rod bands retired 2026-10-29 with the rods (spent uids: VXX1ME3YWS
    # BK-M-E1-ROD, DQYV0CA18A BK-M-C1-ROD, 016TC9913X BK-M-W4-ROD, 7T3GDF98A5 BK-M-S1-ROD,
    # ETQ6V0Y07Z BK-M-S1-ROD-S2), and PE3FV6DGRM BK-M-S2-ROD with the porch track (2026-12-21).
    # The ceiling tracks fasten to joists.
    WallBacking(uid="VBFFYKBZJW", tag="BK-M-CLN-RACK", wall_ref="W-M-CLN",
                start=inch(4.75), length=inch(10.5),
                elevation=inch(46), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="laundry drying rack (48 in.)"),
    # RM-M-CLOSET (plan/closet.py). The PAX wall rails are 2x8s at 86"; the rail sits at
    # the frames' 93" top. Notch round the suite stack (x 12'-6") and the supplies (15'-9",
    # 16'-5") rising in these two walls.
    WallBacking(uid="QZAD6KWB50", tag="BK-M-CLN-PAX", wall_ref="W-M-CLN", face="right",
                start=inch(32.75), length=inch(30.25),
                elevation=inch(86), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="PAX wall rail (93 in.)"),
    WallBacking(uid="M80101YTFN", tag="BK-M-CLN2-PAX", wall_ref="W-M-CLN2", face="right",
                elevation=inch(86), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="PAX wall rail (93 in.)"),
    # The wire corner's north-leg back clips, x 8'-5 3/8"..11'-1 3/8", run to the stud at
    # 11'-5 1/4". The west leg's clips land in BK-M-BA2E2-HIGH and -GRAB (backing_wet.py).
    # Off the closet's finished floor, so they follow its carpet (1" since 2026-11-01).
    WallBacking(uid="KEX2RE1ERV", tag="BK-M-CLN-WIRE-HI", wall_ref="W-M-CLN", face="right",
                start=inch(3.375), length=inch(35.875),
                elevation=inch(70.5), datum="finished-floor", height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="closet wire shelf clips (upper tier, 80 in.)"),
    WallBacking(uid="D11W25Y0H8", tag="BK-M-CLN-WIRE-LO", wall_ref="W-M-CLN", face="right",
                start=inch(3.375), length=inch(35.875),
                elevation=inch(30.5), datum="finished-floor", height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="closet wire shelf clips (lower tier, 40 in.)"),
    WallBacking(uid="TFRQMAPD74", tag="BK-M-BDN2-PEGS", wall_ref="W-M-BDN2", face="left",
                start=inch(15.25), length=inch(53.875),
                elevation=inch(62), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="closet robe peg rail (64 in.)"),
    # RM-M-BED's two J1 sconces (plan/lighting_main.py), backplates 52"-56" AFF.
    WallBacking(uid="4Z8EB4TJKF", tag="BK-M-BDN1-SCONCE", wall_ref="W-M-BDN1", face="right",
                start=inch(64.75), length=inch(14.5),
                elevation=inch(52), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="ED-M-BED-SCONCE-W backplate"),
    WallBacking(uid="8XQQ84MBC0", tag="BK-M-BDN2-SCONCE", wall_ref="W-M-BDN2", face="right",
                start=inch(48.75), length=inch(14.5),
                elevation=inch(52), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="ED-M-BED-SCONCE-E backplate"),
    # RM-S-SUITEBATH's robe pegs (plan/placeables.py), on W-S-SBS's bath face by the vanity.
    WallBacking(uid="7ZWH2X1FEM", tag="BK-S-SBS-PEGS", wall_ref="W-S-SBS", face="left",
                start=inch(80.75), length=inch(15.5),
                elevation=inch(62), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="suite bath robe peg rail (64 in.)"),
    WallBacking(uid="ZRCH8QVDBK", tag="BK-M-C2-MIRROR-LO", wall_ref="W-M-C2", face="left",
                start=inch(3.25), length=inch(33.5),
                elevation=inch(12), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="plain Hubba Pill mirror bottom (12 in.)"),
    WallBacking(uid="4S4VEJSEKV", tag="BK-M-C2-MIRROR-HI", wall_ref="W-M-C2", face="left",
                start=inch(3.25), length=inch(33.5),
                elevation=inch(68), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="plain Hubba Pill upper mounting zone (74 in.)"),
    # Split round the stack bay (2026-11-01): PR-M-S-BATH1-DRAIN at x=5'-0" and the hall-bath
    # CW riser stand between north-face studs 005 (4'-0") and 007 (5'-4"), so no block there.
    WallBacking(uid="8YJBD0RKJR", tag="BK-M-STOS-SHELF", wall_ref="W-M-STOS",
                length=inch(48.75),
                elevation=inch(64), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="mudroom shelf (66 in.)"),
    WallBacking(uid="QX2YH9NZ51", tag="BK-M-STOS-SHELF-E", wall_ref="W-M-STOS",
                start=inch(64.75),
                elevation=inch(64), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="mudroom shelf (66 in.), east of the stack bay"),
    WallBacking(uid="GWVBD431GV", tag="BK-M-N1-DISP", wall_ref="W-M-N1",
                start=inch(66.5), length=inch(27),
                elevation=inch(12), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="APPL-M-DISP switch box and air-switch bracket (14 in.)"),
    # Dropped 34" -> 31 1/2" (2026-10-02) so one band takes both the SEKTION base suspension
    # rail at the frame top (33 1/2") down the whole wall.
    WallBacking(uid="GRFFVAA88Y", tag="BK-M-E1-MIXER", wall_ref="W-M-E1",
                elevation=inch(31.5), height=inch(7.25), profile="2x8",
                material_ref="spf",
                purpose="SEKTION base suspension rail (33 1/2 in.)"),
    WallBacking(uid="SBE1761N5C", tag="BK-M-C5-MID", wall_ref="W-M-C5", face="right",
                elevation=inch(71.5), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="over-fridge and over-freezer lower restraint (73 1/2 in.)"),
    # Stock cold-run frames hang from their TOP brackets; the bottom band cannot carry them.
    WallBacking(uid="R6Y3P8N2KC", tag="BK-M-C5-COLD-TOP", wall_ref="W-M-C5",
                elevation=inch(89.5), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="SEKTION cold-run suspension rail (93 1/2 in. tops)"),
    WallBacking(uid="WVN7RFKJP6", tag="BK-M-C5-HIGH", wall_ref="W-M-C5",
                elevation=inch(81.5), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="tall cabinet top course rail (83 1/2 in.)"),
    # The carrier bay, king face to king face.
    WallBacking(uid="QJSHFZFDY3", tag="BK-M-HS1-AP", wall_ref="W-M-HS1",
                start=inch(16.53125), length=inch(19.75),
                elevation=inch(22), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="FURN-M-BATH1-AP access panel frame"),
    # FX-M-PORCH-HYD's seat. The hydrant states a WALL/24" mount on the element as of
    # 2026-09-15 (plan/fixtures.py); before that it inherited a default FLOOR mount and
    # resolved at 1 1/4", so there was nothing at 24" for a band to be missing behind.
    #
    # The hydrant sits at 152", in the bay between stud-006 (east face 144 3/4") and
    # king-1-l0 (west face 158"), so one block fills that bay. It spanned the bay west of it
    # too while the hydrant still stood on stud-006 at 144".
    WallBacking(uid="HTKFF371E9", tag="BK-M-S1-HYD", wall_ref="W-M-S1",
                start=inch(144.75), length=inch(13.25),
                elevation=inch(19), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="wall hydrant seat (FX-M-PORCH-HYD, 22 in.)"),
    # W-M-STRW's coat-nook hook rails: painted poplar 1x4 between the exposed studs, flat on
    # the back of the 1/2" MDO (the "left", stair-side, stud face). Bottoms 42"/60" AFF; the
    # LVP stands +1". Visible trim, not concealed backing (reviewer, 2026-10-23). The low rail
    # starts at the 34'-0" stud: the bay north of it is REG-M-XFER-MUD's louver (37"-49" AFF).
    WallBacking(uid="D84QQ4FE73", tag="BK-M-STRW-HOOK-LOW", wall_ref="W-M-STRW", face="left",
                start=inch(24), elevation=inch(43), height=inch(3.5), profile="0.75x3.5",
                material_ref="poplar-trim-paint", purpose="coat hook rail, low (42 in. AFF)"),
    WallBacking(uid="NCB5N0AFKN", tag="BK-M-STRW-HOOK-HIGH", wall_ref="W-M-STRW", face="left",
                elevation=inch(61), height=inch(3.5), profile="0.75x3.5",
                material_ref="poplar-trim-paint", purpose="coat hook rail, high (60 in. AFF)"),
    # The wall heads' mounting plates, a 2x8 at the head's bottom across its width, stud
    # face to stud face. BED and LIVING sit over window headers, so their bays are king to king.
    WallBacking(uid="0B5895WEGX", tag="BK-M-S1-HP2-BED", wall_ref="W-M-S1", face="left",
                start=inch(159.5), length=inch(47.75),
                elevation=inch(91), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="EQ-M-HP2-BED mounting plate"),
    WallBacking(uid="JQE71GJE4E", tag="BK-M-S2-HP2-LIVING", wall_ref="W-M-S2", face="left",
                start=inch(5.34375), length=inch(34.25),
                elevation=inch(91), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="EQ-M-HP2-LIVING mounting plate"),
    # The gym head's plate on W-B-CS (2026-11-14), 2x8 at the head's bottom from the corner
    # pack to D-B-SAUNA's south king (moved north 2026-11-25); past it the head screws to the LVL header. Retagged in place (was
    # BK-B-S3FR-HP2-GYM).
    WallBacking(uid="CN23B6178E", tag="BK-B-CS-HP2-GYM", wall_ref="W-B-CS", face="left",
                start=inch(49.875), length=inch(38),
                elevation=inch(82.75), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="EQ-B-HP2-GYM mounting plate"),
]

SECOND_BACKING = [
    # Over D-S-BALCONY's header, which sits 2 1/2" back from the board.
    WallBacking(uid="0BRE1AVJDN", tag="BK-S-S2-BALCONY-SHADE", wall_ref="W-S-S2",
                start=inch(5.5), length=inch(69),
                elevation=inch(91), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="FURN-S-STUDY-SHADE-BALCONY brackets"),
    # SEKTION high rail: cabinet top 94 1/2" AFF, near-top rail, plus 1 1/2" of floor
    # build-up above the storey datum. The 90"..97 1/4" course spans the mounting screws.
    # Two bands because the rail crosses the staggered/bearing wall split at x=70 1/2".
    WallBacking(uid="8T3FH878AV", tag="BK-S-BD-N-SEKTION", wall_ref="W-S-BD-N", face="left",
                start=inch(7.385), length=inch(63.115), elevation=inch(90),
                height=inch(7.25), profile="2x8", material_ref="spf",
                purpose="SEKTION high-cabinet suspension rail, bathroom face"),
    WallBacking(uid="KDV747MSCM", tag="BK-S-BD-N1B-SEKTION", wall_ref="W-S-BD-N1B", face="left",
                start=inch(0), length=inch(9.25), elevation=inch(90),
                height=inch(7.25), profile="2x8", material_ref="spf",
                purpose="SEKTION rail continuation to the bathroom-door king"),
    WallBacking(uid="PKRGE2ZNBP", tag="BK-S-PS2-SHELF", wall_ref="W-S-PS2",
                elevation=inch(78), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="suite closet upper wire shelf clips (80 in. AFF)"),
    WallBacking(uid="E73A1C7740", tag="BK-S-PS2-SHELF-LO", wall_ref="W-S-PS2",
                elevation=inch(38), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="suite closet lower wire shelf clips (40 in. AFF)"),
    WallBacking(uid="0C6ST8E3ET", tag="BK-S-C4B-ROD", wall_ref="W-S-C4B", face="right",
                elevation=inch(64), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="closet shelf and rod (66 in.)"),
    WallBacking(uid="SSFZHEF02B", tag="BK-S-C4B-SHELF-18", wall_ref="W-S-C4B", face="right",
                elevation=inch(17), height=inch(5.5), profile="2x6",
                material_ref="spf", purpose="north hall closet shelf (18 in.)"),
    WallBacking(uid="98BACMYQX7", tag="BK-S-C4B-SHELF-34", wall_ref="W-S-C4B", face="right",
                elevation=inch(33), height=inch(5.5), profile="2x6",
                material_ref="spf", purpose="north hall closet shelf (34 in.)"),
    WallBacking(uid="99NBQ583QF", tag="BK-S-C4B-SHELF-50", wall_ref="W-S-C4B", face="right",
                elevation=inch(49), height=inch(5.5), profile="2x6",
                material_ref="spf", purpose="north hall closet shelf (50 in.)"),
    WallBacking(uid="3F30CGGN1B", tag="BK-S-C4B-SHELF-82", wall_ref="W-S-C4B", face="right",
                elevation=inch(81), height=inch(5.5), profile="2x6",
                material_ref="spf", purpose="north hall closet shelf (82 in.)"),
    WallBacking(uid="QY4ZK9WZ6S", tag="BK-S-CH-S-AP", wall_ref="W-S-CH-S",
                start=inch(0), length=inch(15.25),
                elevation=inch(34), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="bath 1 chase access panel frame"),
    # FX-S-BALCONY-HYD's seat, the balcony half of the same 2026-09-15 mount fix. One bay, one
    # block, both ends bearing: W-S-S1's stud-003 at 144" to king-2-l0 at 158 3/4", so the
    # block runs 144 3/4"..158" under the hydrant at 12'-8" (2026-11-03).
    WallBacking(uid="E5817BZ266", tag="BK-S-S1-HYD", wall_ref="W-S-S1",
                start=inch(144.75), length=inch(13.25),
                elevation=inch(21), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="wall hydrant seat (FX-S-BALCONY-HYD, 24 in.)"),
    # BED1-3's PAX rails (plan/bedroom_wardrobes.py), one 2x8 at 86" as BK-M-CLN-PAX. BW1/BW2
    # run the corner frame (4" off the south wall) plus the 19 5/8" frame, stud-000 to the
    # door's king; it stays under the REG-S-HP-BED1/2 side collar at 97 1/8". BD2 runs all
    # three frames from stud-004 to the east wall.
    WallBacking(uid="351NHAQ233", tag="BK-S-BW1-PAX", wall_ref="W-S-BW1", face="right",
                start=inch(3.625), length=inch(62.25),
                elevation=inch(86), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="PAX wall rail (93 in.)"),
    WallBacking(uid="HPV9RM2SBC", tag="BK-S-BW2-PAX", wall_ref="W-S-BW2", face="right",
                start=inch(0), length=inch(65.375),
                elevation=inch(86), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="PAX wall rail (93 in.)"),
    # East shelf frames: rail backing spans stud-002..005 around the 45 3/4"..65 3/8" frame.
    # The SS2 rail fasteners reach the wood backing through BED1's resilient channel.
    WallBacking(uid="AK5C5N4Q60", tag="BK-S-SS2-PAX-EAST", wall_ref="W-S-SS2", face="left",
                start=inch(32), length=inch(48),
                elevation=inch(86), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="East PAX shelf frame wall rail (93 in.)"),
    WallBacking(uid="WWKGDCM4PA", tag="BK-S-BD1-PAX-EAST", wall_ref="W-S-BD1", face="left",
                start=inch(32), length=inch(48),
                elevation=inch(86), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="East PAX shelf frame wall rail (93 in.)"),
    WallBacking(uid="XK6128ZS78", tag="BK-S-BD2-PAX", wall_ref="W-S-BD2", face="left",
                start=inch(64), length=inch(98.375),
                elevation=inch(86), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="PAX wall rail (93 in.)"),
    # The 20 1/2" pier between two windows 4'-0" apart has an open bay between its kings, so the
    # short girts there need a flat 2x6 to screw to, tight to the sheathing.
    WallBacking(uid="MHP4MCZP5X", tag="BK-S-N2-GIRT-48", wall_ref="W-S-N2", face="right",
                start=inch(40.75), length=inch(14.5), elevation=inch(47),
                height=inch(5.5), profile="2x6", material_ref="spf",
                purpose="girt screw block between the windows, against the sheathing"),
    WallBacking(uid="QCNRN0J81G", tag="BK-S-N2-GIRT-72", wall_ref="W-S-N2", face="right",
                start=inch(40.75), length=inch(14.5), elevation=inch(71),
                height=inch(5.5), profile="2x6", material_ref="spf",
                purpose="girt screw block between the windows, against the sheathing"),
]

GARAGE_BACKING = [
    WallBacking(uid="YJH79SSVTK", tag="BK-G-W-RAIL-TOP", wall_ref="W-G-W",
                start=ft(22, 0.75), length=inch(15.625),
                elevation=inch(43.25), height=inch(11.25), profile="2x12",
                material_ref="spf", purpose="handrail brackets (RL-G-SERVICE, head of flight)"),
    WallBacking(uid="057H90RPGT", tag="BK-G-W-RAIL-MID", wall_ref="W-G-W",
                start=ft(20, 0.75), length=inch(22.5),
                elevation=inch(29.25), height=inch(11.25), profile="2x12",
                material_ref="spf", purpose="handrail bracket (RL-G-SERVICE, mid-flight)"),
    WallBacking(uid="1FTWGZ1WJ3", tag="BK-G-W-RAIL-FOOT", wall_ref="W-G-W",
                start=ft(18, 0.75), length=inch(22.5),
                elevation=inch(17.375), height=inch(11.25), profile="2x12",
                material_ref="spf", purpose="handrail brackets (RL-G-SERVICE, foot of flight)"),
    # The EVSE's four screws (APPL-G-EVSE, 42"..52 1/4" AFF), one bay between studs at 20' and
    # 22'. The slab is 22" under this wall's base, so 19 1/2" here is 41 1/2" AFF.
    WallBacking(uid="1X2QB7105T", tag="BK-G-S-EVSE", wall_ref="W-G-S",
                start=ft(14, 0.75), length=inch(22.5),
                elevation=inch(19.5), height=inch(11.25), profile="2x12",
                material_ref="spf", purpose="EVSE wall mount (APPL-G-EVSE)"),
    # The garage subpanel ED-G-PANEL's backboard screws (48"..66.9" AFF), the bay between the
    # studs at 14' and 16'. 24" here is 46" AFF, under the board's bottom screws.
    WallBacking(uid="0C23C6K1H7", tag="BK-G-S-PANEL", wall_ref="W-G-S",
                start=inch(96.75), length=inch(22.5),
                elevation=inch(24), height=inch(11.25), profile="2x12",
                material_ref="spf", purpose="garage subpanel backboard (ED-G-PANEL)"),
    # RL-BW-ENTRY's head return (rail centre ~47" over the sill datum), the bay between
    # D-G-SERVICE's east king pack and the stud at 12'-0", let in from the outdoor face.
    WallBacking(uid="HBQ556725H", tag="BK-G-S-RAIL-HEAD", wall_ref="W-G-S", face="right",
                start=inch(47.5), length=inch(23.75),
                elevation=inch(41.5), height=inch(11.25), profile="2x12",
                material_ref="spf", purpose="handrail return (RL-BW-ENTRY, head of flight)"),
    # RL-BW-ENTRY's foot return (rail centre ~22" over the sill datum), same bay as the
    # panel's band but let in from the outdoor face, under the ZIP.
    WallBacking(uid="VDB9SEX087", tag="BK-G-S-RAIL-FOOT", wall_ref="W-G-S", face="right",
                start=inch(96.75), length=inch(22.5),
                elevation=inch(16), height=inch(11.25), profile="2x12",
                material_ref="spf", purpose="handrail return (RL-BW-ENTRY, foot of flight)"),
    # DR-238's four holes at stations 221.5/222.6/233.4/234.5in, 98 5/8in AFF.
    # Fill the bay at x 24'..26'; the slab here is 19.1in below this wall's base.
    # Fit the 2x6 flush to the inside stud face and fasten both ends to the studs.
    WallBacking(uid="KTVH44DV78", tag="BK-G-S-HEATER", wall_ref="W-G-S", face="left",
                start=inch(216.75), length=inch(22.5),
                elevation=inch(76.75), height=inch(5.5), profile="2x6",
                material_ref="spf", purpose="EQ-G-HEATER DR-238 swivel brackets, 98 5/8in AFF"),
]

ATTIC_BACKING = [
    # IKEA requires the SUNNERSTA kitchenette (FURN-A-STUDIO-BAR-BASE, plan/placeables.py) be
    # anchored to the wall, and a 44 1/8" x 54 3/4" flat-pack on an attic deck is exactly the
    # thing that walks away from an unanchored screw. 46" puts a 2x8 flat at 46"..53 1/4", which
    # takes the unit's own top rail (~52") anywhere along its run, 3 7/8"..48" on this wall.
    # ** THE RAKE IS WHY IT IS NOT HIGHER. ** W-A-BATH-S runs from x 9'-7 1/2" east, where the
    # 6:12 underside `1 1/2" + x/2` is only 4'-11 1/4"; a band any taller runs its west end into
    # the roof plane, which is `structural.member_interference`'s business and not a guess.
    WallBacking(uid="DHRK7N7J1Y", tag="BK-A-BATH-S", wall_ref="W-A-BATH-S",
                start=inch(0), length=inch(47.25),
                elevation=inch(46), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="SUNNERSTA kitchenette wall anchor rail"),
    WallBacking(uid="YQYFFHW9T6", tag="BK-A-BATH-S-SINK", wall_ref="W-A-BATH-S",
                start=inch(16.75), length=inch(30.5),
                elevation=inch(25), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="bar sink hanger (27 in.)"),
    # ED-A-HP1-AH-DISC (plan/electrical_attic.py) straddles the stud at 36"; two bays, face to face.
    WallBacking(uid="NSYWSTQN8A", tag="BK-A-C2B-HP1-DISC", wall_ref="W-A-C2B", face="right",
                start=inch(20.75), length=inch(30.5),
                elevation=inch(45), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="ED-A-HP1-AH-DISC enclosure"),
    # The 20 1/2" pier between two windows 4'-0" apart has an open bay between its kings, so the
    # short girts there need a flat 2x6 to screw to, tight to the sheathing.
    WallBacking(uid="MPPT87688P", tag="BK-A-S2-GIRT-24", wall_ref="W-A-S2", face="right",
                start=inch(56.75), length=inch(14.5), elevation=inch(23),
                height=inch(5.5), profile="2x6", material_ref="spf",
                purpose="girt screw block between the windows, against the sheathing"),
    WallBacking(uid="677CH5BFFT", tag="BK-A-S2-GIRT-48", wall_ref="W-A-S2", face="right",
                start=inch(56.75), length=inch(14.5), elevation=inch(47),
                height=inch(5.5), profile="2x6", material_ref="spf",
                purpose="girt screw block between the windows, against the sheathing"),
    WallBacking(uid="R3DJ4HKT09", tag="BK-A-S3-GIRT-24", wall_ref="W-A-S3", face="right",
                start=inch(40.75), length=inch(14.5), elevation=inch(23),
                height=inch(5.5), profile="2x6", material_ref="spf",
                purpose="girt screw block between the windows, against the sheathing"),
    WallBacking(uid="8B18T9XQW3", tag="BK-A-S3-GIRT-48", wall_ref="W-A-S3", face="right",
                start=inch(40.75), length=inch(14.5), elevation=inch(47),
                height=inch(5.5), profile="2x6", material_ref="spf",
                purpose="girt screw block between the windows, against the sheathing"),
]
