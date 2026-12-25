"""``jurisdiction.toml``: a shipped place, extended for the city or county a house stands in.

It holds values and checklist lines. A rule is code and cannot be written here
(docs/jurisdiction-toml-format.md, which also says what belongs in ``Site`` instead).
"""

from __future__ import annotations

from dataclasses import MISSING, dataclass, fields, replace
from pathlib import Path

from typehaus.jurisdictions import (
    JurisdictionProfile,
    PermitItemSpec,
    PrescriptiveEnvelope,
    UnknownProfile,
    get_profile,
)
from typehaus.preferences.settings_file import SettingsFile

_FILE = SettingsFile("jurisdiction.toml")
_KEYS = ("extends", "name", "values", "climate", "permit_items")
#: What a place may state for itself. The code editions are not here: they are the rules'.
_VALUES = ("effective_date", "frost_depth_in", "soil_bearing_psf", "soil_class",
           "seismic_design_category", "weathering", "ice_barrier", "seal_certification",
           "deferral_rule")


@dataclass(frozen=True)
class HousePlace:
    profile: JurisdictionProfile
    extends: str  #: the shipped place's name, as the file spells it


def house_profile(house_dir: Path) -> HousePlace | None:
    """The profile the house's file makes of the place it extends, or ``None`` without one."""
    data = _FILE.read(house_dir)
    if data is None:
        return None
    _FILE.known(data, _KEYS)
    _FILE.require(data, ("extends", "name"))
    extends, name = (_FILE.typed(data[key], str, key) for key in ("extends", "name"))
    try:
        base = get_profile(extends)
    except UnknownProfile as exc:
        raise _FILE.error("extends", str(exc)) from exc
    if _shipped(name):
        raise _FILE.error("name", f"{name!r} is a shipped place; give this one its own name")
    lines = _permit_items(_FILE.rows(data, "permit_items", "[[permit_items]]"), base)
    values = _FILE.values(JurisdictionProfile, _FILE.table(data, "values"), "[values]", _VALUES)
    if base.frost_depth_in is not None and "frost_depth_in" in values:
        # The adopted depth is a floor: a city may dig deeper, never shallower.
        values["frost_depth_in"] = max(values["frost_depth_in"], base.frost_depth_in)
    if values.get("seismic_design_category", base.seismic_design_category) \
            != base.seismic_design_category:
        values["seismic_basis"] = ""  # the state's reason is for the state's category
    ours = {check_id for line in lines for check_id in line.check_ids}
    return HousePlace(replace(
        base, name=name, climate=_climate(_FILE.table(data, "climate"), base.climate),
        permit_items=base.permit_items + lines,
        permit_exclusions=tuple(row for row in base.permit_exclusions if row[0] not in ours),
        **values,
    ), extends)


def _shipped(name: str) -> bool:
    try:
        get_profile(name)
    except UnknownProfile:
        return False
    return True


def _climate(table, base: PrescriptiveEnvelope | None) -> PrescriptiveEnvelope | None:
    """The base's climate row with the file's values over it; the table's own six numbers where
    the base has none. ``wall_options`` is pairs, which a settings file cannot spell."""
    if not table:
        return base
    names = [f.name for f in fields(PrescriptiveEnvelope) if f.name != "wall_options"]
    values = _FILE.values(PrescriptiveEnvelope, table, "[climate]", names)
    if base is not None:
        return replace(base, **values)
    _FILE.require(table, [f.name for f in fields(PrescriptiveEnvelope) if f.default is MISSING],
                  "[climate]")
    return PrescriptiveEnvelope(**values)


def _permit_items(rows, base: JurisdictionProfile) -> tuple[PermitItemSpec, ...]:
    out: list[PermitItemSpec] = []
    for n, row in enumerate(rows, start=1):
        where = f"[[permit_items]] entry {n}"
        _FILE.require(row, ("label", "check_ids"), where)
        line = _FILE.record(PermitItemSpec, row, where)
        if not line.check_ids:
            raise _FILE.error(where, "check_ids is empty, so nothing could answer the line")
        if any(line.label == other.label for other in (*base.permit_items, *out)):
            raise _FILE.error(where, f"the checklist already has a line {line.label!r}")
        out.append(line)
    return tuple(out)
