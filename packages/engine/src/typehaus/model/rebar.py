"""ASTM A615 deformed bar sizes — pure data, imported by both ``engineering/`` and ``takeoff/``.

This table is the one place the engine states what a ``#5`` *is*. It lives in ``model/``
rather than in either consumer because both need it and neither may import the other:
``takeoff/`` billing a bar has to weigh it, ``engineering/`` sizing one has to know its area
and diameter, and a BOM that reached into ``engineering/`` for the number would move every
time a calc's ``BASIS_VERSION`` moved. Quantities are the product; a record is not.

Weights are the nominal ASTM A615 unit masses (lb/ft), which is what steel is bought and
billed by. They are the *bare* bar: a galvanizing coating adds roughly 0.5-1% of mass and
is inside the coated bar's $/lb rate, not a separate quantity.
"""

from __future__ import annotations

from typing import Literal, NamedTuple

from typehaus.model.base import HausModel
from typehaus.model.registry import register_constructor
from typehaus.quantities import Length, inch


class Bar(NamedTuple):
    """One ASTM A615 bar size: area in², nominal diameter in, unit weight lb/ft."""

    area_in2: float
    diameter_in: float
    weight_plf: float


#: Keyed on the bar designation number (``#5`` -> ``5``). ASTM A615/A615M Table 1.
BARS: dict[int, Bar] = {
    3: Bar(0.11, 0.375, 0.376),
    4: Bar(0.20, 0.500, 0.668),
    5: Bar(0.31, 0.625, 1.043),
    6: Bar(0.44, 0.750, 1.502),
    7: Bar(0.60, 0.875, 2.044),
    8: Bar(0.79, 1.000, 2.670),
    9: Bar(1.00, 1.128, 3.400),
    10: Bar(1.27, 1.270, 4.303),
    11: Bar(1.56, 1.410, 5.313),
}


def bar(number: int) -> Bar | None:
    """``BARS`` lookup that answers ``None`` rather than raising on an unknown size.

    Every caller here reads a bar number out of house-authored text or an authored spec, so
    an unrecognised size is a modelling fact to report, not an engine bug to crash on.
    """
    return BARS.get(number)


#: The bar designations this engine knows, ascending — for a finding that has to say so.
KNOWN_BARS: tuple[int, ...] = tuple(sorted(BARS))


class HookConfinement(HausModel):
    """Ties or stirrups enclosing one row's hooks inside the member it anchors in.

    ACI 318-19 Table 25.4.3.2 takes ψr 1.0 where ``Ath >= 0.4 Ahs``, and §25.4.3.3 counts a
    tie in Ath only when there are two or more, at ≤ 8 db (of the hooked bar) centres —
    parallel ties within 15 db of the hooked bars' centreline, perpendicular ones evenly
    distributed along ℓdh. ``count`` is per hooked end; ``legs`` is how many legs of EACH tie
    are credited, stated by the author because the code leaves the reading to the drawing.
    """

    bar: int
    count: int
    spacing: Length
    legs: int
    orientation: Literal["perpendicular", "parallel"]


class BarSpec(HausModel):
    """One role of bar in a cage or a mat: what size, how it is laid out, how it is coated.

    ``spacing`` and ``count`` are the two shapes reinforcement comes in and they are not
    interchangeable. A **wall or a slab** is reinforced by a bar every so often — the
    quantity is a spacing, and the member's length decides how many there are. A **column
    or a pier cage** is reinforced by a stated number of bars around a circle — the quantity
    is a count, and the member's length decides nothing. Authoring a spacing where a count
    belongs turns "(4) #5 vertical" into a per-foot rate; authoring a count where a spacing
    belongs makes a 40'-0" wall and a 4'-0" one carry the same steel. Exactly one of the two
    is required, and ``integrity`` says so rather than guessing.

    ``role`` is what this bar DOES, because that is what a limit state asks for: flexure
    wants the bar on the tension face and nothing else, and a tie is not a flexural bar at
    any spacing. ``dowels`` is the lap into the pour below, which is a length of bar the BOM
    must carry and no limit state grades.

    Axes (decision D7): on a LINEAR host — a strip footing, a beam, a wall acting as one —
    ``x`` runs across the axis and ``y`` along it; on a slab, pad or post footing they are
    plan X/Y. A ``-x`` role is a bar that RUNS in x. ``stirrups`` are open-or-closed shear
    loops in a beam or rib; ``rib`` is the longitudinal bar in each ``ReinforcementSpec.ribs``
    rib. On a wall, a ``horizontal`` authored as ``count`` is that many ROWS (IRC Table
    R404.1.2(1) states rows, not a spacing). ``resolve/rebar`` lays all of it out.
    """

    #: ``electrode`` is a concrete-encased grounding electrode (NEC 250.52(A)(3), decision
    #: #123): ``count`` bars along a strip's axis in the bottom layer, graded by no
    #: structural limit state and never making a footing "reinforced" for R403.1.
    role: Literal["vertical", "horizontal", "top-x", "top-y", "bottom-x", "bottom-y",
                  "ties", "stirrups", "dowels", "rib", "electrode"]
    #: Bar designation number: 5 for a ``#5``. Unknown sizes report rather than crash.
    bar: int
    #: Centre-to-centre spacing — the wall-and-slab shape. Exclusive with ``count``.
    spacing: Length | None = None
    #: How many bars — the cage shape. Exclusive with ``spacing``. On a footing or pad mat
    #: role it is edge steel: that many bars bundled at EACH edge of the mat.
    count: int | None = None
    #: How many layers of this role, e.g. a mat top AND bottom authored as one row. The
    #: quantity multiplies; the flexural lever arm does not, which is why a two-layer mat
    #: still gets its ``d`` from the cover and not from this.
    layers: int = 1
    #: Overrides the pour's ``ConcreteSpec.bar_coating`` for this role alone. Rare, and real:
    #: a cage whose ties are black inside a galvanized vertical bar is a false economy, but
    #: a dowel lapped into a black-bar pour below is not.
    coating: str | None = None
    #: Which wall face the bars sit behind. ``None``: centred for one layer, both faces for
    #: two. Interior/exterior follow the assembly's layer order (layer 0 is interior).
    face: Literal["interior", "exterior", "center"] | None = None
    #: Standard hooks (ACI 318-19 §25.3.1) at these ends of a straight bar. ``None`` is
    #: straight; ties, stirrups and dowels carry their own hooks regardless. On a wall
    #: ``vertical``, ``"start"`` runs the bar continuous from the footing below on a foot.
    hooks: tuple[Literal["start", "end"], ...] | None = None
    #: Mat, rib and beam rows only: which standard hook ``hooks`` bends. ``None`` is 90°; a
    #: 180° hook stands ``D + 2 db`` tall where a 90° tail needs ``D/2 + db + 12 db``.
    hook_kind: Literal["std90", "std180"] | None = None
    #: Beam ``top-y``/``bottom-y`` hooks only: which way the tail turns. ``None`` is the
    #: layout's convention, into the member's own depth (top row down, bottom row up). A
    #: row anchored in a support that stands ABOVE the joint turns ``"up"`` into it (ACI
    #: 318-19 §25.3.1: the tail must sit in concrete of the same placement).
    hook_turn: Literal["up", "down"] | None = None
    #: Hooked rows only: the ties enclosing those hooks (ACI 318-19 §25.4.3.3) — the ψr 1.0
    #: credit when the hooked bars sit closer than 6 db. ``None``: none are credited.
    hook_ties: HookConfinement | None = None
    #: Stirrups/ties: the distance from EACH end of the member they are confined to. On a
    #: footing, pad or slab mat role: the length each bar line keeps at EACH end — corner steel
    #: that does not cross the middle. A zoned mat role is not per-foot steel along the run.
    zone: Length | None = None
    #: Dowels only: the straight length cast into the pour BELOW the joint. ``None`` means
    #: the drawing does not say, and a column on a wall then cannot grade its development
    #: (``deck_post_basis._dowel_anchorage``) — a pad or footing is bounded by its own depth.
    embedment: Length | None = None
    #: Dowels only: how far the bar projects PAST the joint into the pour above, where it
    #: laps the row it carries. ``None`` means the drawing does not say, and the class B lap
    #: (ACI 318-19 §25.5.2.1) is then printed against nothing rather than graded.
    projection: Length | None = None
    #: Ties/stirrups only: the bend angle of the hook that closes the loop, degrees. ACI
    #: 318-19 §25.7.1.3/§25.7.1.6 want 135° on a closed hoop resisting torsion (90° is
    #: permitted only where the member is not subject to torsion and the end is restrained
    #: by a slab). ``None`` is an unstated detail, not a 90° claim.
    tie_hook_degrees: int | None = None
    #: Dowels only: the cold joint they cross. ``"roughened"`` is ACI 318-19 Table
    #: 22.9.4.2's "intentionally roughened to a full amplitude of about 1/4 in." with the
    #: laitance removed, and is what earns μ = 1.0λ in shear friction; ``None`` or
    #: ``"not_roughened"`` is graded at 0.6λ.
    joint_surface: Literal["roughened", "not_roughened"] | None = None
    #: Mat roles only: tags of pours placed WITH this one that this role carries on into. At
    #: each bar end a named pour abuts, a splice bar is laid beside the bar — a class lap on
    #: this side, through both covers, and a class lap past the joint into the neighbour —
    #: so a joint the concrete makes continuous is not one the steel leaves open.
    continues_into: tuple[str, ...] | None = None
    #: Prose the struct cannot hold — a hook, a stagger, a "top of footing to 6\" below
    #: grade". For the drawing; nothing grades it.
    note: str | None = None


class RibLayout(HausModel):
    """The concrete ribs of a stay-in-place joist form, as the form's published detail gives them.

    ``direction`` is the plan axis the ribs RUN in; rib centrelines sit at ``offset`` +
    k·``spacing`` across it, measured from the slab outline's minimum coordinate. ``width``
    is the rib's narrowest width (what cover is taken from) and ``depth`` its concrete depth
    below the cap's underside.
    """

    direction: Literal["x", "y"]
    spacing: Length
    width: Length
    depth: Length
    offset: Length = inch(0)


class ReinforcementSpec(HausModel):
    """The steel a pour actually contains — authored on the ELEMENT, not on its type.

    On the element because a stem's steel follows *its* height and a footing's follows *its*
    width: two walls sharing one ``Assembly`` do not share one bar schedule. The mix is the
    opposite — one ticket from one plant — which is why :class:`~typehaus.model.assembly.
    ConcreteSpec` lives on the assembly's layer and this lives here. The engineering records
    key on element tags for the same reason.

    ``cover`` here overrides the pour's ``ConcreteSpec.cover`` for this element only, and
    exists because the two faces of a retaining stem genuinely differ: the earth face is
    cast against a form with spacers and the exposed face is not, and ACI's 3" is written
    for concrete cast against *earth*. A single number per element is the honest limit of
    what this schema says; where the two faces need different cover, that is a drawing note
    and a ``BarSpec.note``, not a number this type can carry.

    **This does not replace the free-text ``vertical_reinforcement`` fields.** Both may be
    authored; the struct governs every graded number and the string stays for the drawing.
    ``integrity.reinforcement_spec_agrees`` raises an ERROR where both exist and disagree,
    which is what makes keeping both safe rather than merely convenient.
    """

    bars: tuple[BarSpec, ...]
    cover: Length | None = None
    #: ACI 318-19 §25.5.2.1 splice class. ``"B"`` is the ordinary answer wherever every bar
    #: is spliced at one section, which a column base always is.
    lap_class: Literal["A", "B"] | None = None
    #: Mill length the bars are bought in; runs longer than it are lapped. ``None`` is the
    #: engine default of 40'-0".
    stock_length: Length | None = None
    #: The rib module of a ribbed (joist-form) slab, which ``rib`` and ``stirrups`` roles need.
    ribs: RibLayout | None = None
    source: str | None = None

    @property
    def is_structural(self) -> bool:
        """Any bar but an ``electrode``: a grounding-only spec leaves the pour plain."""
        return any(entry.role != "electrode" for entry in self.bars)


def is_reinforced(spec: ReinforcementSpec | None) -> bool:
    """Whether a pour is reinforced for a structural limit state (R403.1's plain table)."""
    return spec is not None and spec.is_structural


for _name, _obj in (("BarSpec", BarSpec), ("ReinforcementSpec", ReinforcementSpec),
                    ("RibLayout", RibLayout), ("HookConfinement", HookConfinement)):
    register_constructor(_name, _obj)
