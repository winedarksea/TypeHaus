"""Which catalog hanger a designation means: the one reading the drawn body, the seat check and
the refusal of a house part under a library name share."""

from __future__ import annotations

from math import isclose

from typehaus.hardware.hanger_dimensions import (
    HHUS410_DIMENSIONS,
    HU_DIMENSIONS,
    HUCQ_DIMENSIONS,
    IUS_DIMENSIONS,
    IUS_FLANGE_WIDTHS,
    IUS_HEIGHTS,
    LRU_DIMENSIONS,
    LSSR_DIMENSIONS,
    LUC_DIMENSIONS,
    LUS_DIMENSIONS,
    THA422_DIMENSIONS,
    HangerDimensions,
)

MEMBER_SIZE_TOLERANCE_IN = 1 / 32
FAMILY_ONLY_IJOIST_FLANGE_WIDTHS_IN = (2.0, 2.5)


def _sawn_model(family: str, width: float | None, depth: float | None) -> str | None:
    if width is None or depth is None:
        return None
    # A family-only annotation cannot establish an engineered-member product. This
    # real stamping is a representative for the current 2-1/2-inch I-joist rows.
    if family == "LUS" and any(isclose(width, flange, abs_tol=MEMBER_SIZE_TOLERANCE_IN)
                                for flange in FAMILY_ONLY_IJOIST_FLANGE_WIDTHS_IN) and (
            isclose(depth, 11.875, abs_tol=MEMBER_SIZE_TOLERANCE_IN)):
        return "LUS210-2"
    dimensions = LUS_DIMENSIONS if family == "LUS" else HU_DIMENSIONS
    for nominal_width, suffix in ((1.5, "2"), (3.0, "2"), (3.5, "4"), (4.5, "2")):
        fits_single_rim = family == "LUS" and nominal_width == 1.5 and 0 < width <= 1.5
        if not fits_single_rim and not isclose(width, nominal_width,
                                              abs_tol=MEMBER_SIZE_TOLERANCE_IN):
            continue
        ply_suffix = "-2" if nominal_width == 3.0 else "-3" if nominal_width == 4.5 else ""
        if family == "LUS":
            size = 4 if depth <= 3.5 else 6 if depth <= 5.5 else 8 if depth <= 7.25 else (
                10 if depth <= 11.25 else 14)
        else:
            size = 4 if depth <= 3.5 else 6 if depth <= 5.5 else 8 if depth <= 7.25 else (
                10 if depth <= 9.25 else 12)
        model = f"{family}{suffix}{size}{ply_suffix}"
        return model if model in dimensions else None
    return None


def _ius_model(width: float | None, depth: float | None) -> str | None:
    if width is None or depth is None:
        return None
    height_name = next((name for name, height in IUS_HEIGHTS.items()
                        if isclose(depth, height, abs_tol=MEMBER_SIZE_TOLERANCE_IN)), None)
    width_name = next((name for name, (maximum_flange, _) in IUS_FLANGE_WIDTHS.items()
                       if width <= maximum_flange + MEMBER_SIZE_TOLERANCE_IN), None)
    return f"IUS{width_name}/{height_name}" if width_name and height_name else None


def select_hanger(part: str, member_width_in: float | None = None,
                  member_depth_in: float | None = None
                  ) -> tuple[str, HangerDimensions | None]:
    """``(shape, catalog row)`` for a designation: the one dispatch the mesh and the seat-fit
    check share. Shapes: lsc, tha, lssr, ius, folded, concealed, or "" for no record."""
    model = part.strip().upper()
    for finish in ("SS", "Z", "PC"):
        if model.endswith(finish):
            model = model[:-len(finish)]
            break
    if model == "LSC":
        return "lsc", None
    if model == "THA422":
        return "tha", THA422_DIMENSIONS
    if model == "LSSR":
        if member_width_in is None:
            return "", None
        model = next((name for name, dims in LSSR_DIMENSIONS.items()
                      if member_width_in <= dims.clear_width_in), "")
    if model in LSSR_DIMENSIONS:
        return "lssr", LSSR_DIMENSIONS[model]
    if model in LRU_DIMENSIONS:  # a hinged sloped seat too, drawn as the LSSR's
        return "lssr", LRU_DIMENSIONS[model]
    if model == "IUS":
        model = _ius_model(member_width_in, member_depth_in) or ""
    if model in IUS_DIMENSIONS:
        return "ius", IUS_DIMENSIONS[model]
    if model == "LUS":
        model = _sawn_model("LUS", member_width_in, member_depth_in) or ""
    if model in LUS_DIMENSIONS:
        return "folded", LUS_DIMENSIONS[model]
    if model in LUC_DIMENSIONS:
        return "concealed", LUC_DIMENSIONS[model]
    if model == "HHUS410":
        return "folded", HHUS410_DIMENSIONS
    if model in ("HU", "HUC"):
        selected = _sawn_model("HU", member_width_in, member_depth_in)
        return ("concealed" if model == "HUC" else "folded",
                HU_DIMENSIONS[selected] if selected else None)
    if model.startswith("HUC") and not model.startswith("HUCQ"):
        plain_model = "HU" + model[3:]
        if plain_model in HU_DIMENSIONS:
            return "concealed", HU_DIMENSIONS[plain_model]
    if model in HU_DIMENSIONS:
        return "folded", HU_DIMENSIONS[model]
    if model == "HUCQ":
        selected = _sawn_model("HU", member_width_in, member_depth_in)
        aliases = {"HU210-2": "HUCQ210-2-SDS", "HU212-2": "HUCQ210-2-SDS",
                   "HU210-3": "HUCQ210-3-SDS", "HU212-3": "HUCQ210-3-SDS",
                   "HU48": "HUCQ410-SDS", "HU410": "HUCQ410-SDS",
                   "HU412": "HUCQ412-SDS"}
        model = aliases.get(selected or "", "")
    if model in HUCQ_DIMENSIONS:
        return "concealed", HUCQ_DIMENSIONS[model]
    return "", None
