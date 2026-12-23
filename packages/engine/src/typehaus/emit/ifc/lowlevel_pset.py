"""Property-set attachment, written in one pass.

``pset.add_pset`` + ``pset.edit_pset`` spend most of their time rediscovering that a new set
is new. For that (usual) case the same entities are created here, in the same order, so ids
match; anything else still goes through the api.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

_PRIMITIVES = (str, float, bool, int, type(None))


@lru_cache(maxsize=512)
def _is_templated(schema_identifier: str, name: str) -> bool:
    """Whether buildingSMART types this set's properties (then ``edit_pset`` must cast)."""
    import ifcopenshell.util.pset

    return ifcopenshell.util.pset.get_template(schema_identifier).get_by_name(name) is not None


def _is_new_occurrence_pset(f: Any, element: Any, name: str) -> bool:
    if not element.is_a("IfcObject") or _is_templated(f.schema_identifier, name):
        return False
    return all(not rel.is_a("IfcRelDefinesByProperties")
               or rel.RelatingPropertyDefinition.Name != name for rel in element.IsDefinedBy)


def ensure_pset(f: Any, element: Any, name: str, props: dict[str, Any]) -> None:
    """Attach a property set to an element (ported ensure_pset)."""
    if not (all(isinstance(value, _PRIMITIVES) for value in props.values())
            and _is_new_occurrence_pset(f, element, name)):
        import ifcopenshell.api

        pset = ifcopenshell.api.run("pset.add_pset", f, product=element, name=name)
        ifcopenshell.api.run("pset.edit_pset", f, pset=pset, properties=props)
        return
    import ifcopenshell.guid
    from ifcopenshell.api.owner import create_owner_history

    owner = create_owner_history(f)
    pset = f.create_entity("IfcPropertySet", GlobalId=ifcopenshell.guid.new(),
                           OwnerHistory=owner, Name=name)
    if owner is not None:
        owner = create_owner_history(f)
    f.create_entity("IfcRelDefinesByProperties", GlobalId=ifcopenshell.guid.new(),
                    OwnerHistory=owner, RelatedObjects=[element],
                    RelatingPropertyDefinition=pset)
    values = []
    for key, value in props.items():
        if value is None:
            continue
        if isinstance(value, str):
            nominal = f.create_entity("IfcLabel", str(value))
        elif isinstance(value, float):
            nominal = f.create_entity("IfcReal", float(value))
        elif isinstance(value, bool):
            nominal = f.create_entity("IfcBoolean", value)
        else:
            nominal = f.create_entity("IfcInteger", int(value))
        values.append(f.create_entity("IfcPropertySingleValue", Name=key, NominalValue=nominal))
    pset.HasProperties = values
