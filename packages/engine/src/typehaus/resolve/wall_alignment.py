"""Where a wall's node-to-node axis sits in its layer stack: the named face it aligns on."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from typehaus.model.assembly import AssemblyInterface


def is_centred(alignment: object) -> bool:
    return getattr(alignment, "role", "center") in ("center", "")


def axis_offset_from_interior(added: list, alignment: object, total: float,
                              interfaces: Iterable[AssemblyInterface] = ()) -> float:
    """Where the node-to-node axis sits, measured from the interior face outward.

    ``FaceRef.offset`` shifts the axis off the named face, positive = further outboard.
    That is what lets a layer be added to one side of an existing wall without moving the
    layer that actually holds the datum — e.g. lining the sauna side of a bearing wall
    while the concrete stays centred on the structural grid.
    """
    shift = getattr(alignment, "offset", None) if alignment is not None else None
    return (face_offset_from_interior(added, alignment, total, interfaces)
            + (shift.meters if shift is not None else 0.0))


def face_offset_from_interior(added: list, alignment: object, total: float,
                              interfaces: Iterable[AssemblyInterface] = ()) -> float:
    """The named face's distance from the interior face; the centre for a face it has not."""
    role = "center" if is_centred(alignment) else str(getattr(alignment, "role", ""))
    face = None if role == "center" else named_face(added, role, interfaces)
    if face is None:
        return total / 2.0
    index, outboard = face
    return float(sum(add_t for _layer, add_t, _cavity in added[:index + outboard]))


def named_face(added: list, role: str,
               interfaces: Iterable[AssemblyInterface] = ()) -> tuple[int, bool] | None:
    """``(layer index, outboard?)`` of a face role, or ``None`` when the stack has no such face.

    The assembly's published interface wins, then the layer of exactly that name
    (``<layer>-ext`` / ``<layer>-int``), then the layer that shares its first word and the
    longest leading part, so ``concrete-ext`` still finds a ``concrete-core``.
    """
    names = _faced_layers(added)
    iface = next((i for i in interfaces if i.role == role), None)
    if iface is not None and iface.layer_name in names:
        return names[iface.layer_name], iface.outboard
    target = role.removeprefix("face:")
    outboard = target.endswith("ext")
    base = target.removesuffix("-ext").removesuffix("-int")
    if base in names:
        return names[base], outboard
    word = base.split("-")[0]
    near = [name for name in names if base.startswith(f"{name}-") or name.startswith(f"{word}-")]
    if not near:
        return None
    return names[max(near, key=lambda name: _shared_length(name, base))], outboard


def _faced_layers(added: list) -> dict[str, int]:
    """Layer name -> first index, less coatings: a paint film has no face to align on."""
    names: dict[str, int] = {}
    for index, (layer, add_t, cavity) in enumerate(added):
        if add_t == 0.0 and not cavity and getattr(layer, "slot", None) is None:
            continue
        names.setdefault(_name(layer), index)
    return names


def face_roles(added: list, interfaces: Iterable[AssemblyInterface] = ()) -> list[str]:
    """Every role :func:`named_face` answers exactly, for the author who missed."""
    return [*(f"{name}-{side}" for name in _faced_layers(added) for side in ("ext", "int")),
            *(iface.role for iface in interfaces), "center"]


def _name(layer: Any) -> str:
    return str(getattr(layer, "name", ""))


def _shared_length(a: str, b: str) -> int:
    return next((i for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y),
                min(len(a), len(b)))
