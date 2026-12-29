# haus: editable
from typehaus import Furniture, Location, Mount, MountKind, WallAttachment
from typehaus.model import inch

# The gold stencil on the court's LP face (owner, 2026-12-28): columns 8", 97 1/2" and 187" from
# the panel's west end, the crest centred over WIN-B-SAUNA between the battens. Stations run from
# each wall's west node. Placed only with the LP face (params/court_face.py).
# notes/court_face_lp_panel.md section 2b.
COURT_STENCIL = [
    Furniture(uid="AWJCJR2QGE", tag="ST-SG-COLUMN-W", type_ref="FT-STENCIL-COLUMN",
              location=Location(attachment=WallAttachment(
                  wall_ref="W-B-S2-FR", face="right", distance_from_start=inch(4.25))),
              mount=Mount(kind=MountKind.WALL, elevation=inch(9.5))),
    Furniture(uid="DF6EQJRX3M", tag="ST-SG-COLUMN-C", type_ref="FT-STENCIL-COLUMN",
              location=Location(attachment=WallAttachment(
                  wall_ref="W-B-S2-FR", face="right", distance_from_start=inch(93.75))),
              mount=Mount(kind=MountKind.WALL, elevation=inch(9.5))),
    Furniture(uid="0WYE4HTMRG", tag="ST-SG-COLUMN-E", type_ref="FT-STENCIL-COLUMN",
              location=Location(attachment=WallAttachment(
                  wall_ref="W-B-S3-FR", face="right", distance_from_start=inch(85.25))),
              mount=Mount(kind=MountKind.WALL, elevation=inch(9.5))),
    Furniture(uid="XRD1ZMEARE", tag="ST-SG-CREST", type_ref="FT-STENCIL-CREST",
              location=Location(attachment=WallAttachment(
                  wall_ref="W-B-S2-FR", face="right", distance_from_start=inch(50))),
              mount=Mount(kind=MountKind.WALL, elevation=inch(70.375))),
]
