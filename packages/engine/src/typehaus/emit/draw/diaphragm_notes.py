"""Fastening notes for a roof deck that carries wind, on both sides of a joint it crosses."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from typehaus.emit.draw.hardware_marks import hardware_items
from typehaus.emit.draw.structural_words import support_words
from typehaus.emit.draw.view_titles import roof_name
from typehaus.model import Roof
from typehaus.model.enums import RoofForm

if TYPE_CHECKING:
    from typehaus.emit.draw.roof_framing_level import RoofFrame
    from typehaus.resolve.model import ResolvedModel

_TAG = re.compile(r"\b[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+\b")
_WORDS = ((re.compile(r"(?<=\d)in\b"), '"'), (re.compile(r">="), "at least "),
          (re.compile(r"\bHDG\b"), "galvanized"), (re.compile(r"\bBEFORE\b"), "before"),
          (re.compile(r"\b(?:UN)?BLOCKED\b"), lambda m: m.group(0).lower()))


def recipe_words(model: ResolvedModel, marks: dict, text: str) -> str:
    """An authored fastening recipe with the model's tags put in marks or words."""
    parts = {item.part: item.mark for item in hardware_items(model)}
    text = re.sub(r"(?<=[A-Z0-9])/-[A-Z0-9]+\b", "", text)  # a second tag's short form

    def word(match: re.Match) -> str:
        tag = match.group(0)
        element = model.plan.by_tag(tag)
        if element is None:
            return tag
        if element.element_kind == "Connector":
            return f"{parts.get(element.size, '')} {element.size}".strip()
        if element.element_kind == "Roof":
            return f"the {roof_name(model, tag).lower()}"
        return support_words(model, tag, marks)

    text = re.sub(rf" \({_TAG.pattern}\)", lambda m: "" if model.plan.by_tag(
        m.group(0)[2:-1]) is not None else m.group(0), text)
    text = _TAG.sub(word, text)
    for pattern, words in _WORDS:
        text = pattern.sub(words, text)
    return text.strip()


def diaphragm_framing_notes(model: ResolvedModel, frame: RoofFrame) -> list[str]:
    notes = []
    marks, tags = frame.marks, {roof.tag for roof in frame.roofs}

    def say(head: str, text: str) -> None:
        notes.append(f"{head}: {recipe_words(model, marks, text)}".rstrip(". ") + ".")

    for roof in frame.roofs:
        element = model.plan.by_tag(roof.tag)
        spec = element.diaphragm if isinstance(element, Roof) else None
        if spec is None:
            continue
        say(f"{roof_name(model, roof.tag)} deck nailing", spec.fastening)
        for recipe in spec.collector_blocking:
            say(f"Collector blocks over {support_words(model, recipe.collector, marks)}, "
                f"{_wood(model, recipe.material)}", recipe.fastening)
        if spec.panel_edge_blocking:
            say(*_panel(model, spec.panel_edge_blocking, element.form, ""))
    for owner in model.plan.all_elements():
        if not isinstance(owner, Roof) or owner.diaphragm is None:
            continue
        delivery = owner.diaphragm.delivers_to
        if not (delivery and delivery.joint_nailing and tags & {owner.tag, delivery.roof}):
            continue
        recipe = delivery.joint_nailing
        say(f"Joint between the {roof_name(model, owner.tag).lower()} and the "
            f"{roof_name(model, delivery.roof).lower()}, {_wood(model, recipe.material)}",
            recipe.fastening)
        # The owner's continuous first sheet course reaches the other roof's first bay.
        panel = owner.diaphragm.panel_edge_blocking
        if delivery.roof in tags and owner.tag not in tags and recipe.continuous_deck and panel:
            say(*_panel(model, panel, owner.form, f" in the bay beside the "
                                                  f"{roof_name(model, owner.tag).lower()}"))
    return notes


def _wood(model: ResolvedModel, ref: str) -> str:
    material = model.plan.library.material(ref)
    return material.name if material else "species and grade not stated"


def _panel(model: ResolvedModel, panel, form: RoofForm, where: str) -> tuple[str, str]:
    # The blocks are set out from the ridge; a shed has none, so from its low side.
    setout = ("from the low side, on the one slope" if form is RoofForm.SHED
              else "from the ridge, on both slopes")
    return (f"Panel edge blocks{where}, {_wood(model, panel.material)}",
            f"{panel.stock} on edge, bevel top to deck; {panel.module.fmt()} apart measured "
            f"level {setout}. Cut standard sheets to fit with 1/8in gaps; "
            f"block every panel edge in every bay. {panel.fastening}")
