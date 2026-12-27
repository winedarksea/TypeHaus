"""A deck with no blocking is open only where nothing else holds its joist ends upright."""

from types import SimpleNamespace as NS

from typehaus.emit.draw.framing_schedule import loose_joist_ends


def _member(category, p0, p1, key="m"):
    return NS(category=category, p0=(*p0, 0.0), p1=(*p1, 0.0), child_key=key)


def _loose(members, hangers=()):
    connectors = [NS(kind=NS(value="joist_hanger"), connects=("FS-1",),
                     position=NS(xy_m=xy)) for xy in hangers]
    model = NS(plan=NS(elements_of_kind=lambda _kind: connectors))
    return loose_joist_ends(model, NS(floor=NS(tag="FS-1", members=members)))


def test_a_rim_or_a_hanger_holds_an_end():
    joist = _member("joist", (0.0, 0.0), (2.0, 0.0), "j")
    rim = _member("rim", (0.0, -0.5), (0.0, 0.5))
    assert _loose([joist]) == ["j", "j"]
    assert _loose([joist, rim]) == ["j"]
    assert _loose([joist, rim], hangers=[(2.0, 0.4)]) == []
