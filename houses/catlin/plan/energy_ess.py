# haus: editable
# The battery's alarms, variant "solar-battery" only (plan/energy.py composes them in). The
# battery stands in the open workshop's NE corner; W-B-STR and the ceiling carry Type X in both
# houses. notes/backup_power.md section 3.
from typehaus import (
    Alarm,
    AlarmKind,
    inch,
    pt,
)

ESS_ALARMS = [
    # 2021 IRC R328.7 (not the adopted 2018 book; `advisory.ess_detection`) wants the smoke
    # alarm; the heat alarm is the owner's standard (a cell fails as heat first). On the ceiling
    # over the cabinet's front, south of PR-B-KITCH-DRAIN (y=34'-7"), boxes in the joist bay
    # from y=33'-10", each side of the block at x=8'-0". CKT-LT-BACKUP so they survive an outage.
    Alarm(uid="CBA702AAAA", tag="AL-B-ESS-SMOKE", kind=AlarmKind.SMOKE,
          type_ref="ED-T-ALARM-SMOKE-KIDDE", room="RM-B-WORKSHOP",
          position=pt(inch(86), inch(409)), circuit="CKT-LT-BACKUP"),
    Alarm(uid="CBA703AAAA", tag="AL-B-ESS-HEAT", kind=AlarmKind.HEAT,
          type_ref="ED-T-ALARM-HEAT-KIDDE", room="RM-B-WORKSHOP",
          position=pt(inch(104), inch(409)), circuit="CKT-LT-BACKUP"),
    # The temperature over the battery, readable before anyone goes down (owner, 2026-12-26).
    # Notify only, beside the wired smoke and heat heads.
    Alarm(uid="YVG2Y7SFJZ", tag="AL-B-ESS-TEMP", kind=AlarmKind.TEMPERATURE,
          type_ref="ED-T-FREEZE-ARRE", room="RM-B-WORKSHOP",
          position=pt(inch(95), inch(409))),
]
