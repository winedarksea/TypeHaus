"""The length strings the MEP checks share."""

from typehaus.checks.mep._format import feet_inches


def test_a_length_rounds_before_it_is_split_into_feet() -> None:
    said = [feet_inches(value * 0.0254) for value in (11.97, 35.98, -35.98, 30.0)]
    assert said == ["1'-0.0\"", "3'-0.0\"", "-3'-0.0\"", "2'-6.0\""]
