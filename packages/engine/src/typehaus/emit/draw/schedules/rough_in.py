"""P-601's stub heights where a product's own type gives no connection for the service.

The pipe routed to the fixture alone says where its stub ends, so that height is printed; a
service with neither is one open item. ``None`` is a connection the fixture does not have.
"""

from __future__ import annotations

from collections.abc import Iterator

from typehaus.emit.draw.open_items import OpenItem, open_cell
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.model.enums import Service
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

NONE = "None"
_KEY = "plumbing.rough_in"
_SERVICES = (Service.DRAIN, Service.WATER_COLD, Service.WATER_HOT)


def _types(model: ResolvedModel) -> dict:
    library = model.plan.library
    return {t.tag: t for t in (*library.fixture_types, *library.appliance_types)}


def _served_by_another(model: ResolvedModel, tag: str, service: Service) -> bool:
    """A tub whose deck filler takes the water: the pipe names both, the filler has the port."""
    types = _types(model)
    others = {other for run in model.pipe_runs if run.system == service.value
              and tag in run.serves for other in run.serves if other != tag}
    return any(service in {p.service for p in kind.ports} for other in others
               if (kind := types.get(getattr(model.plan.by_tag(other), "type_ref", None))))


def _stub_z(model: ResolvedModel, tag: str, service: Service) -> float | None:
    """The top end of the pipe that serves only this fixture."""
    ends = [max(run.z_m[0], run.z_m[-1]) for run in model.pipe_runs
            if run.system == service.value and tuple(run.serves) == (tag,) and run.z_m]
    return max(ends, default=None)


def gaps(model: ResolvedModel) -> Iterator[tuple[object, object, Service, float | None]]:
    """(fixture, type, service, height of the stub or None) for each service it needs and its
    type gives no connection for."""
    types = _types(model)
    for element in (*model.plan.elements_of_kind("Fixture"),
                    *model.plan.elements_of_kind("Appliance")):
        kind = types.get(element.type_ref)
        if kind is None:
            continue
        have = {port.service for port in kind.ports}
        for service in _SERVICES:
            if service not in kind.needs or service in have \
                    or _served_by_another(model, element.tag, service):
                continue
            # An appliance's waste drops into a standpipe: its pipe does not give the rim.
            known = service is not Service.DRAIN or element.element_kind == "Fixture"
            yield element, kind, service, (_stub_z(model, element.tag, service) if known
                                           else None)


def stub_height(z: float | None, floor: float) -> str:
    return open_cell(_KEY) if z is None else feet_inches_8th((z - floor) / M_PER_IN)


def rough_in_items(model: ResolvedModel) -> list[OpenItem]:
    if not any(z is None for *_what, z in gaps(model)):
        return []
    return [OpenItem("Rough-in heights not stated in the fixture schedule: set them by the "
                     "maker's rough-in sheet.", "Plumber, before rough-in", key=_KEY)]
