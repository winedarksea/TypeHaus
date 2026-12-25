"""WP1.2 tests — closed arithmetic, parse∘fmt and to_source→eval round-trips."""

from __future__ import annotations

from typehaus.quantities import Length, Pitch, deg, ft, inch, m, mm, r_us


def test_closed_arithmetic() -> None:
    assert (ft(12, 6) + inch(6)).fmt() == "13'-0\""
    assert round((ft(10) - ft(3)).feet, 6) == 7.0
    area = ft(4).times_length(ft(3))
    assert round(area.sq_ft, 3) == 12.0


def test_unit_preservation_through_source() -> None:
    for q in (ft(12, 6), inch(6), mm(1000), m(3)):
        assert type(eval(q.to_source(), {"ft": ft, "inch": inch, "mm": mm, "m": m})) is Length


def test_parse_roundtrip() -> None:
    for text in ("12'-6\"", "48\"", "12'-6 1/2\""):
        parsed = Length.parse(text)
        assert Length.parse(parsed.fmt()) == parsed


def test_a_leading_minus_negates_the_whole_parsed_length() -> None:
    for q in (ft(-7, -10), ft(-3), inch(-6), ft(0, -0.5)):
        assert Length.parse(q.fmt()) == q, q.fmt()
    assert Length.parse("-6\"") == inch(-6)


def test_a_negative_length_prints_its_own_size() -> None:
    """The sign leads the pair: flooring the feet printed -7/8" as -1'-11 1/8"."""
    assert m(-0.022098).fmt() == "-0'-0 7/8\""
    assert ft(-7, -10).fmt() == "-7'-10\""
    assert ft(-2).fmt() == "-2'-0\""
    assert mm(-0.2).fmt() == "0'-0\""  # rounds to zero, so no sign


def test_pitch_to_angle() -> None:
    assert round(Pitch(rise=12, run=12).to_angle().degrees, 1) == 45.0


def test_r_value_canonical() -> None:
    assert round(r_us(40).r_us, 1) == 40.0
    assert deg(90).radians > 1.5


def test_arithmetic_result_source_holds_its_value() -> None:
    """A result used to keep its left operand's args: ``(ft(1) + ft(1)).to_source()`` was
    ``ft(1)``. Write-back would have pasted that wrong number into plan source."""
    from typehaus.quantities.length import _from_source

    results = (ft(1) + ft(1), ft(10) + mm(7), ft(0) - inch(6), -ft(2, 6), inch(1) / 3,
               mm(5) * 3, abs(m(-1.25)), inch(166.6875))
    for q in results:
        assert _from_source(q.to_source()) == q, (q.to_source(), q.meters)
    assert (ft(1) + ft(1)).to_source() == "ft(2)"
    assert (-ft(2, 6)).to_source() == "ft(-2, -6)"
