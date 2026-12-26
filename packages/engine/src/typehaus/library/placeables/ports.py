"""Service-port layouts for fixtures set out from plain dimensions, in inches.

Each port is in its product's local frame: +y toward the product's back, z from its body base
(``resolve/mep_sleeves.expected_port_point``). A floor bowl's base is the finished floor, so its
flange is z=0. The stub heights are the house's setout, so the caller gives them.
"""

from __future__ import annotations

from typehaus.model import PortCertainty, Service, ServicePort, inch


def lav_ports(depth_in: float, *, trap_aff_in: float, supply_aff_in: float,
              supply_half_spacing_in: float = 3.0, base_in: float = 0,
              certainty: PortCertainty = PortCertainty.EXACT, notes: str = "",
              ) -> tuple[ServicePort, ...]:
    """A lavatory's trap arm and two supply stubs on the wall ``depth_in`` / 2 behind it."""
    return tuple(ServicePort(
        tag=f"LAV-{service.value.upper()}", service=service,
        position=(inch(x), inch(depth_in / 2), inch(z - base_in)),
        connection_size=inch(size), direction=(0, 1, 0), certainty=certainty, notes=notes,
    ) for service, x, z, size in (
        (Service.DRAIN, 0, trap_aff_in, 1.5),
        (Service.WATER_HOT, -supply_half_spacing_in, supply_aff_in, 0.5),
        (Service.WATER_COLD, supply_half_spacing_in, supply_aff_in, 0.5),
    ))


def water_stubs(y_in: float, z_in: float, *, note: str, x_in: float = 4.0,
                direction: tuple[float, float, float] = (0, 1, 0),
                certainty: PortCertainty = PortCertainty.APPROXIMATE,
                ) -> tuple[ServicePort, ...]:
    """A nominal hot/cold stub pair ``x_in`` either side of centre, hot on the left (-x)."""
    return tuple(ServicePort(
        tag=f"STUB-{service.value.upper()}", service=service,
        position=(inch(x), inch(y_in), inch(z_in)), connection_size=inch(0.5),
        direction=direction, certainty=certainty, notes=note,
    ) for service, x in ((Service.WATER_COLD, x_in), (Service.WATER_HOT, -x_in)))


def floor_wc_ports(depth_in: float, wall_gap_in: float, *, source: str,
                   rough_in_in: float = 12.0, stop_note: str = "",
                   wall_stop: tuple[float, float] | None = None,
                   floor_stop: tuple[float, float, float] | None = None,
                   ) -> tuple[ServicePort, ...]:
    """Flange and supply stop for a floor bowl whose tank back stands ``wall_gap_in`` off the
    finished wall, the gap the maker's sheet draws: the flange stays at ``rough_in_in`` and the
    stop on the wall face, both ``wall_gap_in`` behind the china.

    Exactly one stop. ``wall_stop`` = (left of centre, AFF) is EXACT as house setout.
    ``floor_stop`` = (left of centre, proud of the wall, AFF) is a floor-fed stop: a maker's
    sheet draws a wall supply, so the plumber's riser setout governs, approximate.
    """
    if (wall_stop is None) == (floor_stop is None):
        raise ValueError("give exactly one of wall_stop and floor_stop")
    wall_in = depth_in / 2 + wall_gap_in
    if floor_stop is not None:
        left_in, proud_in, aff_in = floor_stop
        cold = ServicePort(
            tag="WC-WATER_COLD", service=Service.WATER_COLD,
            position=(inch(-left_in), inch(wall_in - proud_in), inch(aff_in)),
            connection_size=inch(0.5), direction=(0, 0, -1),
            notes=f'Floor-fed angle stop {left_in}" left of centre, {proud_in}" off the wall, '
                  f'{aff_in}" AFF: house riser setout, clear of the wall base and the china. '
                  f"{source} draws a wall supply only.{stop_note}")
    else:
        left_in, aff_in = wall_stop
        cold = ServicePort(
            tag="WC-WATER_COLD", service=Service.WATER_COLD,
            position=(inch(-left_in), inch(wall_in), inch(aff_in)),
            connection_size=inch(0.5), direction=(0, 1, 0), certainty=PortCertainty.EXACT,
            notes=f'Angle stop {left_in}" left of centre, {aff_in}" AFF, '
                  f"house setout ({source}).{stop_note}")
    return (
        ServicePort(tag="WC-DRAIN", service=Service.DRAIN,
                    position=(inch(0), inch(wall_in - rough_in_in), inch(0)),
                    connection_size=inch(3), direction=(0, 0, -1), certainty=PortCertainty.EXACT,
                    notes=f'Closet flange at the finished floor, the {rough_in_in:g}" published '
                          'rough-in off the finished wall; the tank back stands '
                          f'{wall_gap_in}" off it.'),
        cold,
    )


def floor_drain_port(x_in: float, y_in: float, z_in: float = 0.0, *,
                     size_in: float = 2.0, exact: bool = False, note: str) -> ServicePort:
    """A drain straight down through the floor under the fixture."""
    return ServicePort(tag="DRAIN", service=Service.DRAIN,
                       position=(inch(x_in), inch(y_in), inch(z_in)),
                       connection_size=inch(size_in), direction=(0, 0, -1),
                       certainty=PortCertainty.EXACT if exact else PortCertainty.APPROXIMATE,
                       notes=note)
