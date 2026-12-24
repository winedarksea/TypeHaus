"""What a build-up's layers are called: thickness first, then the material's own name."""

from __future__ import annotations

import re

from typehaus.emit.draw.detail_components.stack_dimensions import dim_text
from typehaus.emit.draw.plan_labels import inches_fraction
from typehaus.emit.draw.view_titles import _NOMINAL
from typehaus.model.assembly import PartitionLayout
from typehaus.model.enums import LayerFunction
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import ResolvedModel

_COATING_IN = 0.02
_SPACING_IN = 16.0       #: what the framing solver lays an unspaced wall at


def _layers(model: ResolvedModel, ref: str) -> list:
    found = model.plan.library.resolve_assembly(ref)
    return [*(found.default_lining or ()), *found.layers] if found is not None else []


def _build_up(model: ResolvedModel, ref: str, framing: str, *, covered: str = "") -> str:
    """The layers from the inside out. ``covered`` names what stands on the sheathing where the
    siding stops short of the wall."""
    merged: list[list] = []   # one material in two sheets reads as one thickness
    for layer in _layers(model, ref):
        if covered and layer.function in (LayerFunction.CLADDING, LayerFunction.AIRGAP):
            continue
        if merged and layer.framing is None and merged[-1][0].framing is None \
                and merged[-1][0].material_ref == layer.material_ref:
            merged[-1][1] += layer.thickness.inches
            continue
        merged.append([layer, layer.thickness.inches])
    words, last = [], None
    for layer, inches in merged:
        if last is not None and (panel := panel_words(model, last, (layer, inches))):
            words[-1] = panel
        else:
            words.append(_layer_words(model, layer, framing, inches))
        last = (layer, inches)
    words.append(covered)
    # "1 1/4" must not wrap to a bare "1" and "1/4".
    return re.sub(r"(\d) (\d+/\d)", "\\1\u00a0\\2", ", ".join(w for w in words if w))


def panel_words(model: ResolvedModel, one: tuple, other: tuple) -> str | None:
    """Foam and the sheathing it is bonded to, sold as one product, as the one panel; ``None``
    for two layers bought apart. Each is ``(layer, inches)``."""
    pair = {layer.function: (layer, inches) for layer, inches in (one, other)
            if layer.framing is None}
    foam, sheet = pair.get(LayerFunction.INSULATION), pair.get(LayerFunction.SHEATHING)
    if foam is None or sheet is None:
        return None
    name, other_name = (_words(model, layer.material_ref) for layer, _in in (foam, sheet))
    brand = name.split()[:2]
    if len(brand) < 2 or not brand[0].isupper() or other_name.split()[:2] != brand:
        return None
    return (f"{dim_text(foam[1] + sheet[1])} {name} (one panel: {dim_text(foam[1])} foam on "
            f"{dim_text(sheet[1])} sheathing)")


def _layer_words(model: ResolvedModel, layer, framing: str,
                 inches: float | None = None) -> str | None:
    inches = layer.thickness.inches if inches is None else inches
    material = _words(model, layer.material_ref)
    if layer.function is LayerFunction.AIRGAP:
        return f"{dim_text(inches)} air space"
    if layer.function is LayerFunction.MEMBRANE:
        return material
    if layer.function is LayerFunction.FINISH and inches <= _COATING_IN:
        return None
    if layer.function is LayerFunction.CLADDING and framing == "rafters":
        seam = " standing seam" if "standing-seam" in layer.material_ref else ""
        return f"{material}{seam} roofing"
    if layer.framing is not None:
        spec = layer.framing
        if layer.function is LayerFunction.FURRING:
            lie = "horizontal " if getattr(spec, "direction", None) == "horizontal" else ""
            return f"{_stock_words(spec.member)} {lie}furring" + (
                f" at {inches_fraction(spec.spacing.inches)}" if spec.spacing else "")
        words = _framing_words(spec.member or _NOMINAL.get(round(inches, 2), ""), spec.spacing,
                               framing, spec)
        fills = [f"{inches_fraction(f.thickness.inches) + ' ' if f.thickness else ''}"
                 f"{_words(model, f.material_ref)}" for f in layer.cavity_fills]
        return f"{words} with {' and '.join(fills)}" if fills else words
    if framing == "studs" and (studs := _studs(model, layer)):
        return studs
    return _sheet(model, layer.material_ref, inches)


def _studs(model: ResolvedModel, layer) -> str | None:
    """A stud core drawn without its framing spec: ``2x4 studs``, no spacing claimed."""
    found = model.plan.library.material(layer.material_ref)
    size = _NOMINAL.get(round(layer.thickness.inches, 2))
    if layer.function is not LayerFunction.STRUCTURE or size is None or found is None:
        return None
    return f"{size} studs" if found.hatch == "lumber" else None


def _sheet(model: ResolvedModel, ref: str, inches: float) -> str:
    words = _words(model, ref)
    if inches < 1.0 / 16.0 or words[:1].isdigit():
        return words   # a film, or a product whose name opens with its thickness
    sixteenths = round(inches * 16)
    # A thick course a hair off a sixteenth is no product's own gauge.
    exact = abs(sixteenths / 16 - inches) < (0.004 if inches < 2.0 else 0.04)
    return f"{dim_text(inches) if exact else inches_fraction(inches)} {words}"


def _words(model: ResolvedModel, ref: str) -> str:
    """A material's own name up to its first qualifier; a product keeps its capitals."""
    found = model.plan.library.material(ref)
    full = found.name if found is not None else ref.replace("-", " ")
    name = " ".join(re.split(r"[,;:—]", re.sub(r"\([^)]*\)", "", full))[0].split())
    first, _, rest = name.strip().partition(" ")
    if any(c.isupper() for c in first[1:]) or any(w[:1].isupper() for w in rest.split()):
        return name.strip()
    return f"{first[:1].lower()}{first[1:]} {rest}".strip()


def _stock_words(member: str) -> str:
    """A sheet strip as its two sizes, ``1/2" x 3 1/2"``; lumber as authored."""
    if not member.endswith(" panel"):
        return member
    section = cross_section(member)
    return (f"{inches_fraction(section.depth_m / 0.0254)} x "
            f"{inches_fraction(section.width_m / 0.0254)}")


def _framing_words(member: str, spacing, noun: str, spec) -> str:
    at = f" at {inches_fraction(spacing.inches if spacing is not None else _SPACING_IN)}"
    if spec is not None and getattr(spec, "roof_frame", None) == "truss":
        return f"roof trusses{at}"
    member = member.partition(":")[0]
    depth, _, rest = member.partition(" ")
    if rest and depth.replace(".", "").isdigit():
        member = f"{inches_fraction(float(depth))} {rest}"
        if "truss" in rest:
            return f"{member}es{at}"
        if rest.endswith("joist"):
            return f"{member}s{at}"
    if spec is not None and spec.layout is PartitionLayout.STAGGERED:
        return f"staggered {member} {noun}{at}"
    return f"{member} {noun}{at}"
