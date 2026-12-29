# haus: editable
# The battery closet, variant "solar-battery" only (plan/energy.py composes it in; the house as
# drawn leaves the NE corner of RM-B-WORKSHOP open). notes/backup_power.md section 3.
from typehaus import (
    Alarm,
    AlarmKind,
    Door,
    FramingSpec,
    Layer,
    LayerFunction,
    LayerMaterial,
    Node,
    Occupancy,
    Post,
    Room,
    StructuralRole,
    Wall,
    from_node,
    ft,
    inch,
    pt,
)

# N-B-ESS-N and N-B-ESS-SE are the storey file's: the x=6'-0" and y=31'-0" wall splits stay.
ESS_NODES = [
    Node(uid="BT88F385N4", tag="N-B-ESS-SW", position=pt(ft(6), ft(31))),
]

ESS_WALLS = [
    # ESS closet's two framed walls: UL U305 wood studs, 5/8" Type X both faces (owner,
    # 2026-10-30) — the library partitions with their gwb swapped to `gwb-x`, no new tag.
    # Steel studs and fire-retardant spray were both declined: the tested build is the cheap
    # one. Type X lid on RM-B-ESS (ROOMS). `advisory.ess_enclosure` grades walls and lid off
    # the resolved layers; the concrete north and the Type X W-B-STR leaf close the box.
    #
    # W-B-ESS-S carries D-B-ESS (it swings IN). W-B-ESS-W is unbroken but for
    # PR-B-KITCH-DRAIN's 2" crossing at y=34'-7", 91"-94 1/4" AFF, where it bores no stud.
    # A nonbearing 2x6 from the earlier crossing, which did. PA-B-ESS-SEAL-W/-E
    # firestop that drain where it passes both closet walls (mep_supply_devices.py).
    Wall(uid="CBW124AAAA", tag="W-B-ESS-W", start_node="N-B-ESS-N",
         end_node="N-B-ESS-SW", assembly="INT_2X6_PARTITION_SINGLE_PLATE", top=ft(8),
         layer_materials=(LayerMaterial(layer="gwb-a", material="gwb-x"), LayerMaterial(layer="gwb-b", material="gwb-x"),),
         interior_room="RM-B-ESS", structural_role=StructuralRole.NONBEARING),
    Wall(uid="CBW125AAAA", tag="W-B-ESS-S", start_node="N-B-ESS-SW",
         end_node="N-B-ESS-SE", assembly="INT_2X4_PARTITION_SINGLE_PLATE", top=ft(8),
         layer_materials=(LayerMaterial(layer="gwb-a", material="gwb-x"), LayerMaterial(layer="gwb-b", material="gwb-x"),),
         interior_room="RM-B-ESS", structural_role=StructuralRole.NONBEARING),
]

ESS_OPENINGS = [
    # ESS closet door: a stock 32x80 steel half-lite prehung on spring hinges
    # (DT-INT-STEEL32-HALFLITE; owner 2026-12-28, not a rated door), centred between the side
    # walls. It swings IN, against the west wall, 8" short of the battery: swung out, an 80"
    # leaf hits DU-ERV-EA. The glass shows the closet with the door shut.
    Door(uid="CBD208AAAA", tag="D-B-ESS", host="W-B-ESS-S", type_ref="DT-INT-STEEL32-HALFLITE",
         position=from_node("N-B-ESS-SW", inch(7.9375)), hinge="west", swing="north"),
]

ESS_ROOMS = [
    # ESS closet: MECHANICAL like the room it's carved from, so it is not habitable space
    # (R327.3). The LID is two 5/8" Type X layers on 2x4s on edge, hung 3 1/2" below
    # the joists so PR-B-KITCH-DRAIN (y=34'-7") and CD-B-GARAGE run above it, outside the box.
    # Face at 7'-5 5/16". The 2x4s span 42" east-west, beside the pipes, between ledgers on the
    # two framed walls; the walls' Type X runs up behind the ledgers to the plates. Keep
    # y=413 1/2"..419" and 422"..424" clear of sticks and ledger.
    Room(uid="CBR408AAAA", tag="RM-B-ESS", name="Battery closet", seed=pt(ft(8), ft(33, 6)),
         occupancy=Occupancy.MECHANICAL, floor_finish="sealed-concrete", unpainted=True,
         ceiling_lining=(
             Layer(name="gwb-x-lid-a", material_ref="gwb-x", thickness=inch(0.625),
                   function=LayerFunction.FINISH),
             Layer(name="gwb-x-lid-b", material_ref="gwb-x", thickness=inch(0.625),
                   function=LayerFunction.FINISH),
             Layer(name="lid-furring", material_ref="spf", thickness=inch(7),
                   function=LayerFunction.FURRING,
                   framing=FramingSpec(member="2x4", direction="horizontal", laid="edge",
                                       spacing=inch(16))),
         )),
]

ESS_ALARMS = [
    # 2021 IRC R328.7 (not the adopted 2018 book; `advisory.ess_detection`) wants the smoke
    # alarm; the heat alarm is the owner's standard (a cell fails as heat first). Both sit
    # INSIDE RM-B-ESS so they sense the cabinet, not the room outside the Type X.
    # CKT-LT-BACKUP so they survive an outage.
    Alarm(uid="CBA702AAAA", tag="AL-B-ESS-SMOKE", kind=AlarmKind.SMOKE,
          type_ref="ED-T-ALARM-SMOKE-KIDDE", room="RM-B-ESS",
          circuit="CKT-LT-BACKUP"),
    Alarm(uid="CBA703AAAA", tag="AL-B-ESS-HEAT", kind=AlarmKind.HEAT,
          type_ref="ED-T-ALARM-HEAT-KIDDE", room="RM-B-ESS",
          circuit="CKT-LT-BACKUP"),
    # The battery closet's temperature, readable before anyone opens the door (owner,
    # 2026-12-26). On the lid by the battery; notify only, beside the wired smoke and heat heads.
    Alarm(uid="YVG2Y7SFJZ", tag="AL-B-ESS-TEMP", kind=AlarmKind.TEMPERATURE,
          type_ref="ED-T-FREEZE-ARRE", room="RM-B-ESS",
          position=pt(inch(108), inch(408))),
]

ESS_POSTS = [
    # The same pack where it crosses W-B-ESS-W, 4 1/4" off the nearest stud on a single plate.
    Post(uid="E6NF49MFZP", tag="P-B-ESS-TRIM", position=pt(ft(6), inch(399.75)), size="5.5x1.5",
         height=inch(93.8125), assembly="POST_CONCEALED_SPF", supported_by="W-B-ESS-W", within_wall="W-B-ESS-W"),
]
