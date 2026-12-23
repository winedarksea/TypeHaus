# haus: editable
from typehaus import AtticAccess, EaveTrim, FasciaBoard, Pitch, Roof, RoofForm, inch, pt

ROOFS = [
    Roof(uid="698NKC3CZZ", tag="RF-MAIN", form=RoofForm.GABLE, pitch=Pitch(6, 12),
         bearing_refs=("W-S1", "W-S2", "W-N1", "W-N2", "W-N3"), assembly="HOUSE_ROOF_TRUSS_VENTED",
         overhang=inch(16), edge_overhangs=(("east", inch(12)), ("west", inch(12))), ridge_direction="x",
         eave_trim=EaveTrim(
             fascia=(FasciaBoard(material="spf", thickness=inch(1.5), depth=inch(5.5)),),
             soffit_material="vinyl-soffit-vented", soffit_thickness=inch(0.25), soffit_vented=True)),
]

ATTIC_ACCESS = [
    AtticAccess(uid="0MP35SBW7R", tag="AA-1", outline=(pt(inch(216.75), inch(100)), pt(inch(239.25), inch(100)),
                pt(inch(239.25), inch(130.5)), pt(inch(216.75), inch(130.5))),
                r_value=60.0, weatherstripped=True, dam_height=inch(18)),
]
