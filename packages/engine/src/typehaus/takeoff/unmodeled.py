"""What the bill leaves out and why (decision #47): one row per kind of thing not billed.

A house standard (``TrimStandard``, ``DuctStandard``) is where its parts come from, so a house
without one bills none of them. Each is named here when the house has something it would bill.
"""

from __future__ import annotations

from collections.abc import Callable

from typehaus.model.enums import PipeSystem
from typehaus.resolve.device_boxes import takes_box
from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff.ply_fasteners import unbilled_ply_beams
from typehaus.takeoff.roofing import shingled_roofs
from typehaus.takeoff.trim_paint import painted_doors, painted_trim
from typehaus.takeoff.window_fasteners import window_install_gaps


def _boxed_devices(model: ResolvedModel) -> int:
    types = {item.tag: item for item in model.plan.library.electrical_device_types}
    return sum(takes_box(item, types.get(item.type_ref or ""))
               for item in model.plan.all_elements()
               if item.element_kind in ("ElectricalDevice", "Alarm"))


def _driver_fed_runs(model: ResolvedModel) -> int:
    types = {item.tag: item for item in model.plan.library.electrical_device_types}
    return sum(run.psu_ref is not None
               and not getattr(getattr(types.get(run.type_ref), "strip", None),
                               "system_cords", False)
               for run in model.light_runs)


def _linesets(model: ResolvedModel) -> int:
    return sum(run.element_kind == "PipeRun" and run.system is PipeSystem.REFRIGERANT
               for run in model.plan.all_elements())


#: (the standard's ``element_kind``, what it bills, how many things in this house need it).
_STANDARDS: tuple[tuple[str, str, Callable[[ResolvedModel], int]], ...] = (
    ("BoxStandard", "device boxes and wall plates", _boxed_devices),
    ("DuctStandard", "duct fittings, hangers and sealant", lambda m: len(m.ducts)),
    ("LedStandard", "LED driver leads and tape connectors", _driver_fed_runs),
    ("LinesetStandard", "refrigerant linesets and their kits", _linesets),
    ("PaintStandard", "door and trim paint",
     lambda m: len(painted_doors(m)) or len(painted_trim(m))),
    ("RoofingStandard", "ice barrier, starter strip, ridge vent, caps, nails and flashing",
     lambda m: len(shingled_roofs(m))),
    ("TrimStandard", "base and door casing", lambda m: sum(o.is_door for o in m.openings)),
)


def unmodeled_procurement(model: ResolvedModel) -> list[dict[str, object]]:
    """``{"item", "type", "units", "reason"}`` rows; ``units`` counts what goes without."""
    authored = {element.element_kind for element in model.plan.all_elements()}
    beams = unbilled_ply_beams(model)
    plies = [{"item": "nails or bolts joining built-up beam plies", "type": "PublishedSpan",
              "units": len(beams), "reason": "no published ply pattern billed (none stated, the "
              f"row is for another member, or treated): {', '.join(beams)}"}] if beams else []
    return [*window_install_gaps(model), *plies,
            *({"item": item, "type": kind, "units": units, "reason": f"no {kind} authored"}
              for kind, item, needing in _STANDARDS
              if kind not in authored and (units := needing(model)))]
