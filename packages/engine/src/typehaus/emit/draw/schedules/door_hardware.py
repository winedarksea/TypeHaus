"""Readable hardware sets and installer instructions for A-601."""


from typehaus.emit.draw.schedules.opening_facts import join_marks, short_name


def _set_key(spec) -> tuple:
    return tuple((item.role, item.product_ref, item.quantity, item.installation,
                  item.height.meters if item.height else None) for item in spec.hardware)


def hardware_set_marks(model):
    """``door type -> HW-n``; types with the same hardware share a set."""
    used = {opening.type_ref for opening in model.openings if opening.is_door}
    numbers: dict[tuple, str] = {}
    return {spec.tag: numbers.setdefault(_set_key(spec), f"HW-{len(numbers) + 1}")
            for spec in sorted(model.plan.library.door_types, key=lambda spec: spec.tag)
            if spec.tag in used and spec.hardware}


def hardware_schedule_rows(model):
    marks = hardware_set_marks(model)
    products = {product.tag: product for product in model.plan.library.products}
    rows, done = [], set()
    for spec in sorted(model.plan.library.door_types, key=lambda spec: spec.tag):
        if spec.tag not in marks or marks[spec.tag] in done:
            continue
        done.add(marks[spec.tag])
        grouped = {}
        for item in spec.hardware:
            key = (item.role, item.product_ref, item.installation)
            count, heights = grouped.setdefault(key, [0, []])
            grouped[key][0] = count + item.quantity
            if item.height:
                heights.append(f'{item.height.inches:g}"')
        for (role, ref, installation), (quantity, heights) in grouped.items():
            product = products.get(ref)
            rows.append((marks[spec.tag], role.replace("_", " "),
                         f"{product.brand} {product.model}" if product else ref,
                         str(quantity), ", ".join(heights) if heights else "Full / kit",
                         installation))
    return rows


def hardware_tables(model, marks):
    """A-601's hardware sets, keyed to the doors that take them, and their framing notes."""
    from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleTable

    rows = hardware_schedule_rows(model)
    if not rows:
        return []
    sets = hardware_set_marks(model)
    doors = {}
    for opening in model.openings:
        if opening.is_door and opening.type_ref in sets:
            doors.setdefault(sets[opening.type_ref], []).append(marks.get(opening.tag))
    keyed = []
    for index, (mark, role, *rest) in enumerate(rows):
        first = index == 0 or rows[index - 1][0] != mark
        keyed.append((mark if first else "", join_marks(doors[mark]) if first else "",
                      role.capitalize(), *rest))
    tables = [ScheduleTable(
        "HARDWARE SETS", ("HW SET", "DOORS", "ITEM", "PRODUCT", "QTY", "HEIGHT", "INSTALLATION"),
        keyed, ("Quantities are for one doorway. Heights are above the bottom of the leaf.",))]
    notes = _framing_notes(model, marks)
    return [*tables, NoteBlock("DOOR FRAMING AND FINISH NOTES", notes)] if notes else tables


def _framing_notes(model, marks) -> tuple[str, ...]:
    """What each door type states about its jambs and its finish."""
    library = model.plan.library
    found: dict[str, list] = {}

    def name(ref: str) -> str:
        material = library.material(ref)
        return short_name(material.name) if material is not None else ref.replace("-", " ")

    types = {spec.tag: spec for spec in library.door_types}
    for opening in model.openings:
        spec = types.get(opening.type_ref) if opening.is_door else None
        jamb = getattr(spec, "jamb_framing", None)
        said = []
        if jamb is not None:
            text = f"{jamb.kings} king and {jamb.jacks} jack stud{'s' * (jamb.jacks > 1)} each side"
            if jamb.blocking:
                text += ", full-depth blocking behind the hardware"
            if jamb.bay_fill_ref:
                fill = name(jamb.bay_fill_ref)
                text += f", {fill} in the stud bay at each jamb"
                if "spray" in fill.lower():
                    text += "; dry the sheathing before spraying"
            said.append(text)
        if getattr(spec, "field_finish", None):
            outside, inside = spec.field_finish
            said.append(f"field finish {name(outside)} outside, {name(inside)} inside")
        for text in said:
            found.setdefault(text, []).append(marks.get(opening.tag))
    return tuple(f"{join_marks(where)}: {text}." for text, where in found.items())
