# haus: editable
# Per-window stool overrides (2026-10-16). MW-STANDARD (plan/millwork.py) derives every
# in-scope stool as bought white oak, 5/4 dressed to 1"; a WindowStool here replaces the
# derived one where the room's colour or its moisture calls for another species. Each copies
# the standard's 1" thickness, 3/4" overhang and 1" horn, and leaves depth derived.
# The living room's east three are in plan/living_east_run.py (ash, flush with the slab).
# The living room's ash pair below is 6/4 at 1 1/4", not the standard's 1".

from typehaus.model import WindowStool, inch


MAIN_WINDOW_STOOLS = [
    # RM-M-BED: black walnut, like the desk's walnut top.
    WindowStool(uid="WNBEDW1001", tag="STOOL-WIN-M-BED-W1", window_ref="WIN-M-BED-W1",
                material_ref="walnut-stool-5q", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
    WindowStool(uid="WNBEDW2001", tag="STOOL-WIN-M-BED-W2", window_ref="WIN-M-BED-W2",
                material_ref="walnut-stool-5q", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
    WindowStool(uid="WNBEDS1001", tag="STOOL-WIN-M-BED-S1", window_ref="WIN-M-BED-S1",
                material_ref="walnut-stool-5q", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
    WindowStool(uid="WNBEDS2001", tag="STOOL-WIN-M-BED-S2", window_ref="WIN-M-BED-S2",
                material_ref="walnut-stool-5q", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
    # The en suite matches its Corian vanity top and tub deck (2026-10-22): same lot, 12 mm
    # with a built-up eased front edge.
    WindowStool(uid="YMJS812EK0", tag="STOOL-WIN-M-BATH2", window_ref="WIN-M-BATH2",
                material_ref="solid-surface-fabricated", thickness=inch(0.472),
                overhang=inch(0.75), horn=inch(1), profile="built-up eased",
                corner_radius=inch(0.5)),
    # Other wet rooms, splash and snowmelt: black locust.
    WindowStool(uid="5STRZYV0G0", tag="STOOL-WIN-M-BATH1-W", window_ref="WIN-M-BATH1-W",
                material_ref="locust-stool-5q", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
    WindowStool(uid="G8JF6NTB0Q", tag="STOOL-WIN-M-MUD", window_ref="WIN-M-MUD",
                material_ref="locust-stool-5q", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
    # The living room's south pair: ash, like the east three and the counters, and 6/4 to
    # 1 1/4" like them, so the ash comes off the mill in one thickness.
    WindowStool(uid="4ECA4GNDDF", tag="STOOL-WIN-M-LIV-S1", window_ref="WIN-M-LIV-S1",
                material_ref="ash-stool-6q", thickness=inch(1.25),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
    WindowStool(uid="REW7HFTZ1B", tag="STOOL-WIN-M-LIV-S2", window_ref="WIN-M-LIV-S2",
                material_ref="ash-stool-6q", thickness=inch(1.25),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
]

SECOND_WINDOW_STOOLS = [
    # Wet rooms: black locust.
    WindowStool(uid="THJZEDDZZ7", tag="STOOL-WIN-S-BATH-W", window_ref="WIN-S-BATH-W",
                material_ref="locust-stool-5q", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
    WindowStool(uid="0XZM97P9X9", tag="STOOL-WIN-S-VANITY-W", window_ref="WIN-S-VANITY-W",
                material_ref="locust-stool-5q", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
    # The suite, beside its cherry headboard band and cherry door casing.
    WindowStool(uid="0P47Q0SJ09", tag="STOOL-WIN-S-SUITE1", window_ref="WIN-S-SUITE1",
                material_ref="cherry-stool-5q", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
    WindowStool(uid="5YJ6CA2KGS", tag="STOOL-WIN-S-SUITE2", window_ref="WIN-S-SUITE2",
                material_ref="cherry-stool-5q", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
    # Circulation uses bought white oak too, for condensation resistance beside the red-oak floor.
    WindowStool(uid="BM3PZ9E8YP", tag="STOOL-WIN-S-HALL-N", window_ref="WIN-S-HALL-N",
                material_ref="oak-stool", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
    WindowStool(uid="V36FYER5MV", tag="STOOL-WIN-S-STAIR-N", window_ref="WIN-S-STAIR-N",
                material_ref="oak-stool", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
    WindowStool(uid="WPWYBS3STB", tag="STOOL-WIN-S-STAIR-N2", window_ref="WIN-S-STAIR-N2",
                material_ref="oak-stool", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
    WindowStool(uid="QRVMXQNDME", tag="STOOL-WIN-S-LINEN-N", window_ref="WIN-S-LINEN-N",
                material_ref="oak-stool", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
]

# WIN-B-SAUNA sits on SAUNA_LINER_ON_EXT_2X6_LP, outside MW-STANDARD's scope, so it is
# authored. Clear cedar heartwood, unfinished, 1/8" off the glass so condensate drains:
# low density reads cool at 190 F where locust, oak and cherry read hot.
BASEMENT_WINDOW_STOOLS = [
    WindowStool(uid="60X3KRP792", tag="STOOL-WIN-B-SAUNA", window_ref="WIN-B-SAUNA",
                material_ref="cedar-sauna-stool", thickness=inch(1),
                overhang=inch(0.75), horn=inch(1), profile="eased"),
]
