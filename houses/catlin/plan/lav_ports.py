"""This house's lavatory wall setout, passed to the library's ``lav_ports``.

These are chosen wall connection stations, not the basin outlet inside the trap. Cabinet
chases and cut-to-fit trap tubes connect the purchased basin to these installation points.
"""

from library.placeables.ports import lav_ports as _lav_ports

from typehaus.model import PortCertainty

TRAP_STUB_AFF_IN = 20.0
SUPPLY_STUB_AFF_IN = 24.0


def lav_ports(depth_in, *, base_in=0, certainty=PortCertainty.EXACT):
    return _lav_ports(
        depth_in, base_in=base_in, certainty=certainty,
        trap_aff_in=TRAP_STUB_AFF_IN, supply_aff_in=SUPPLY_STUB_AFF_IN,
        notes="House wall-stub setout; fit trap and faucet connectors within cabinet chase.")
