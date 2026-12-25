"""Length — canonical meters, authored unit preserved."""

from __future__ import annotations

import re
from enum import Enum
from fractions import Fraction
from typing import TYPE_CHECKING, Any, cast, final

from typehaus.quantities._base import UnitSystem, pydantic_quantity_schema

if TYPE_CHECKING:
    from pydantic import GetCoreSchemaHandler
    from pydantic_core import CoreSchema

    from typehaus.quantities.area import Area

# Ported from ifcplot/units.py — the two constants that must not drift.
M_PER_FT = 0.3048
M_PER_IN = 0.0254
FT_PER_M = 1.0 / M_PER_FT
SF_PER_M2 = 1.0 / (M_PER_FT * M_PER_FT)


class AuthoredUnit(Enum):
    FT_IN = "ft_in"  # authored via ft(feet, inches)
    INCH = "inch"
    MM = "mm"
    M = "m"


@final
class Length:
    """A length in canonical meters that remembers how it was authored.

    Dimensional arithmetic is closed and type-checked: ``Length + Length -> Length``,
    ``Length * float -> Length``, ``Length * Length -> Area``. ``Length + float`` is a
    static type error (no ``__add__`` overload accepts a bare float).
    """

    __slots__ = ("_m", "_unit", "_args")

    _m: float
    _unit: AuthoredUnit
    _args: tuple[float, ...]

    def __init__(self, meters: float, unit: AuthoredUnit, args: tuple[float, ...]) -> None:
        object.__setattr__(self, "_m", float(meters))
        object.__setattr__(self, "_unit", unit)
        object.__setattr__(self, "_args", args)

    # --- accessors -----------------------------------------------------------
    @property
    def meters(self) -> float:
        return self._m

    @property
    def feet(self) -> float:
        return self._m / M_PER_FT

    @property
    def inches(self) -> float:
        return self._m / M_PER_IN

    @property
    def mm(self) -> float:
        return self._m * 1000.0

    # --- arithmetic (closed & type-checked) ----------------------------------
    # A result keeps the left operand's unit but not its args: ``_derived`` spells it from
    # the metres it holds, lazily in ``to_source``, so ``ft(1) + ft(1)`` writes ``ft(2)``.
    def _derived(self, meters: float) -> Length:
        return Length(meters, self._unit, ())

    def __add__(self, other: Length) -> Length:
        return self._derived(self._m + other._m)

    def __sub__(self, other: Length) -> Length:
        return self._derived(self._m - other._m)

    def __mul__(self, k: float) -> Length:
        return self._derived(self._m * k)

    __rmul__ = __mul__

    def __truediv__(self, k: float) -> Length:
        return self._derived(self._m / k)

    def times_length(self, other: Length) -> Area:
        """Length * Length -> Area (explicit; kept off ``__mul__`` for mypy clarity)."""
        from typehaus.quantities.area import Area

        return Area(self._m * other._m)

    def __neg__(self) -> Length:
        return self._derived(-self._m)

    def __abs__(self) -> Length:
        return self._derived(abs(self._m))

    # --- comparison ----------------------------------------------------------
    def __eq__(self, other: object) -> bool:
        return isinstance(other, Length) and abs(self._m - other._m) < 1e-9

    def __lt__(self, other: Length) -> bool:
        return self._m < other._m

    def __le__(self, other: Length) -> bool:
        return self._m <= other._m

    def __gt__(self, other: Length) -> bool:
        return self._m > other._m

    def __ge__(self, other: Length) -> bool:
        return self._m >= other._m

    def __hash__(self) -> int:
        return hash(round(self._m, 9))

    # --- display / source ----------------------------------------------------
    def fmt(self, system: UnitSystem = UnitSystem.IMPERIAL) -> str:
        if system is UnitSystem.METRIC:
            return f"{self.mm:.0f} mm"
        signed_in = round(self.inches * 16) / 16  # nearest 1/16"
        sign, total_in = "-" if signed_in < 0 else "", abs(signed_in)
        feet = int(total_in // 12)
        rem = total_in - feet * 12
        whole = int(rem)
        frac = Fraction(rem - whole).limit_denominator(16)
        parts = f'{whole}'
        if frac != 0:
            parts += f" {frac.numerator}/{frac.denominator}"
        return f'{sign}{feet}\'-{parts}"'

    def to_source(self) -> str:
        args = self._args or _spell(self._m, self._unit)
        if self._unit is AuthoredUnit.FT_IN:
            feet, inches = args
            return f"ft({_num(feet)}, {_num(inches)})" if inches else f"ft({_num(feet)})"
        return f"{_CTOR[self._unit]}({_num(args[0])})"

    def __repr__(self) -> str:
        return f"Length({self.to_source()})"

    # --- parsing -------------------------------------------------------------
    _PARSE = re.compile(
        r"""^\s*(?:(?P<ft>\d+(?:\.\d+)?)\s*')?\s*
             (?:(?P<in>\d+(?:\.\d+)?)?\s*(?:(?P<num>\d+)\s*/\s*(?P<den>\d+))?\s*")?\s*$""",
        re.VERBOSE,
    )

    @classmethod
    def parse(cls, text: str) -> Length:
        """Parse UI/field input like ``12'-6 1/2\"`` or ``48\"``; a leading minus negates it all."""
        t = text.strip()
        sign = -1.0 if t.startswith("-") else 1.0
        t = t.removeprefix("-").lstrip()
        m = cls._PARSE.match(t.replace("-", " ") if "'" in t else t)
        if m and (m.group("ft") or m.group("in") or m.group("num")):
            feet = float(m.group("ft") or 0)
            inches = float(m.group("in") or 0)
            if m.group("num"):
                inches += float(m.group("num")) / float(m.group("den"))
            return ft(sign * feet + 0.0, sign * inches + 0.0)  # + 0.0 drops a -0
        raise ValueError(f"cannot parse length: {text!r}")

    @classmethod
    def __get_pydantic_core_schema__(
        cls, _source: type, _handler: GetCoreSchemaHandler
    ) -> CoreSchema:
        return pydantic_quantity_schema(
            cls, to_canonical=lambda x: m(x), from_source_str=_from_source
        )


def ft(feet: float, inches: float = 0.0) -> Length:
    """Feet-and-inches as ``feet * 12 + inches``, with the sign carried by *each* argument.

    There is no negation of the pair: **a negative length needs the sign on BOTH
    arguments.** ``ft(-7, 10)`` is ``-84 + 10 = -74``″, not the ``-94``″ an author who
    read it as "minus seven-foot-ten" expects — so that combination is rejected outright
    rather than silently producing a length 20″ off in the wrong direction.

    The sibling trap this cannot catch is ``ft(-0, 8)``: ``-0 == 0`` by the time the
    function is called, so it quietly means ``+8``″. Only the source text still knows,
    which is why ``dialect.mixed_sign_ft`` lints for it in editable plans.
    """
    if feet < 0 and inches > 0:
        raise ValueError(
            f"ft({feet}, {inches}): mixed signs. ft(f, i) is f*12 + i, so this is "
            f"{feet * 12 + inches}\u2033, not -{abs(feet) * 12 + inches}\u2033. "
            f"A negative length needs the sign on both arguments: ft({feet}, {-inches})."
        )
    return Length(feet * M_PER_FT + inches * M_PER_IN, AuthoredUnit.FT_IN, (feet, inches))


def inch(x: float) -> Length:
    return Length(x * M_PER_IN, AuthoredUnit.INCH, (x,))


def mm(x: float) -> Length:
    return Length(x / 1000.0, AuthoredUnit.MM, (x,))


def m(x: float) -> Length:
    return Length(x, AuthoredUnit.M, (x,))


_CTOR = {AuthoredUnit.INCH: "inch", AuthoredUnit.MM: "mm", AuthoredUnit.M: "m"}


def _num(x: float) -> str:
    """``:g`` when it is exact (every authored literal up to six digits), else the shortest
    repr that round-trips — ``:g`` alone wrote ``inch(166.6875)`` as ``inch(166.688)``."""
    short = f"{x:g}"
    if float(short) == x:
        return short
    return str(int(x)) if float(x).is_integer() else repr(float(x))


def _spell(meters: float, unit: AuthoredUnit) -> tuple[float, ...]:
    """``meters`` as ``unit``'s args, float noise rounded off well under ``__eq__``'s 1e-9 m.

    ft-in splits the magnitude and signs both parts, as ``macros_common._round_len`` does:
    ``ft(f, i)`` is ``f*12 + i``, so a negative length carries the sign on each argument.
    """
    if unit is AuthoredUnit.FT_IN:
        total = round(meters / M_PER_IN, 9)
        feet, inches = divmod(abs(total), 12.0)
        sign = -1.0 if total < 0 else 1.0
        return (sign * feet + 0.0, sign * round(inches, 9) + 0.0)  # + 0.0 drops a -0
    if unit is AuthoredUnit.INCH:
        return (round(meters / M_PER_IN, 9) + 0.0,)
    if unit is AuthoredUnit.MM:
        return (round(meters * 1000.0, 9) + 0.0,)
    return (round(meters, 12) + 0.0,)


def _from_source(text: str) -> Length:
    """Evaluate a ``to_source()`` string safely (only the four constructors)."""
    env: dict[str, Any] = {"ft": ft, "inch": inch, "mm": mm, "m": m}
    return cast(Length, eval(text, {"__builtins__": {}}, env))  # noqa: S307 - closed constructor env
