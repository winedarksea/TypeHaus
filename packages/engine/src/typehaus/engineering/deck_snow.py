"""Snow on a deck: no member here carries it, so a house with snow has to say why.

Every deck member is graded at IRC Table R301.5's 40 psf live and 10 psf dead. ASCE 7-16
adds snow to the live load (§2.4.1 D + 0.75L + 0.75S, §2.3.1 1.2D + 1.6L + 0.5S), so with any
ground snow the record is INCOMPLETE until the house states one of two bases in
``preferences.toml [structural]``, printed as the owner's own statement:

* ``deck_snow_not_concurrent`` — snow and the deck's live load never act together. The live
  load then governs up to its own 40 psf, and more snow than that is INCOMPLETE;
* ``deck_snow_excluded`` — the decks carry no snow.
"""

from __future__ import annotations

from dataclasses import replace

from typehaus.engineering.house_bases import stated_flag, structural_input
from typehaus.engineering.item import (
    BasisKind,
    EngineeringRecord,
    NotCovered,
    Quantity,
    StatedBasis,
    Status,
)
from typehaus.loads import DECK_DEAD_LOAD_PSF, DECK_LIVE_LOAD_PSF

#: Kinds whose whole load is a deck's: its beam, and a post standing on its joists.
_DECK_KINDS = frozenset({"glulam_beam", "post_bearing"})
#: Kinds graded per cast column: a deck member only where that column carries deck.
_COLUMN_KINDS = frozenset({"deck_post", "spread_footing", "column_base", "column_support",
                           "column_head_joint", "base_rotation"})
#: The input a ``lateral_system`` records for each chord pad its column loads with deck live.
DECK_LIVE_INPUT = "deck_live"

LOADS = (f"{DECK_LIVE_LOAD_PSF:g} psf live + {DECK_DEAD_LOAD_PSF:g} psf dead (IRC Table R301.5)")
_NO_PATH = "no snow load path is built into the joists, beams, columns or stems"

UNGRADED = NotCovered(
    "snow on the deck, drift included",
    f"dead and live load only are graded and {_NO_PATH}; a drift against a taller wall or "
    f"roof is not derived",
    "the sealing engineer", "accepting the live load as governing")
EXCLUDED = NotCovered(
    "snow on the deck, balanced or drifted",
    f"the house's stated basis carries none (section 6); {_NO_PATH}",
    "the owner (stated basis)", "the owner's decision stands unless the basis is revisited")


def deck_snow(ctx: object) -> tuple[float | None, str]:
    """``(psf, where from)``: the house's balanced deck snow, else the ground snow. Never
    ``deck_snow_psf``: that is the joist table's screen, not a design snow."""
    balanced = structural_input(ctx, "deck_balanced_snow_psf")
    if balanced is not None:
        return float(balanced), "preferences.toml [structural] deck_balanced_snow_psf"
    site = getattr(getattr(getattr(ctx, "plan", None), "project", None), "site", None)
    ground = getattr(site, "ground_snow_load_psf", None)
    return (None if ground is None else float(ground)), "Site.ground_snow_load_psf"


def snow_gap(ctx: object) -> str | None:
    """What a deck member still needs before 40 psf live + 10 psf dead can stand for its loads."""
    if structural_input(ctx, "deck_snow_excluded"):
        return None
    psf, where = deck_snow(ctx)
    if psf is None:
        return ("Site.ground_snow_load_psf, to compare the snow on the deck with its "
                f"{DECK_LIVE_LOAD_PSF:g} psf live load")
    apart = bool(structural_input(ctx, "deck_snow_not_concurrent"))
    if psf <= (DECK_LIVE_LOAD_PSF if apart else 0.0):
        return None
    why = (f"is over the {DECK_LIVE_LOAD_PSF:g} psf live load graded here" if apart else
           f"acts with the {DECK_LIVE_LOAD_PSF:g} psf live load in ASCE 7-16 §2.4.1 "
           f"(D + 0.75L + 0.75S) and §2.3.1 (1.2D + 1.6L + 0.5S)")
    way = ("" if apart else "why snow and the deck's live load are not concurrent "
           "(preferences.toml [structural] deck_snow_not_concurrent; enough for snow up to "
           f"{DECK_LIVE_LOAD_PSF:g} psf), or ")
    return (f"the snow on the deck: {psf:g} psf ({where}) {why}, and {_NO_PATH}. State {way}why "
            f"the deck carries none (preferences.toml [structural] deck_snow_excluded); otherwise "
            f"it has to be designed for the snow")


def snow_basis(ctx: object) -> StatedBasis | None:
    """The house's reason its decks carry no snow, or carry it only alone, as the basis it is."""
    reason = structural_input(ctx, "deck_snow_excluded")
    if not reason:
        apart = structural_input(ctx, "deck_snow_not_concurrent")
        return None if not apart else StatedBasis(
            BasisKind.OWNER_BASIS, "deck loads, snow and live load not concurrent", str(apart),
            reopens_if=f"snow on the decks over {DECK_LIVE_LOAD_PSF:g} psf, drift included",
            reference="preferences.toml [structural] deck_snow_not_concurrent")
    return StatedBasis(
        BasisKind.OWNER_BASIS, "deck loads, no snow", str(reason),
        reopens_if=f"snow on the decks, balanced or drifted, is not graded: {_NO_PATH}",
        reference="preferences.toml [structural] deck_snow_excluded; balanced snow compared "
                  "on 01-design-criteria.md")


def snow_inputs(ctx: object) -> tuple[Quantity, ...]:
    """The stated basis as fingerprinted inputs, with the snow it is compared at where that
    decides the record."""
    if flag := stated_flag(ctx, "deck_snow_excluded", "the house states its decks carry no snow"):
        return flag
    flag = stated_flag(ctx, "deck_snow_not_concurrent",
                       "the house states snow and deck live load never act together")
    psf, _where = deck_snow(ctx)
    return (*flag, Quantity("deck_snow", psf, "psf", 0.1, label="snow on the deck")
            ) if flag and psf is not None else flag


def carries_deck(record: EngineeringRecord, ctx: object) -> bool:
    """Whether ``record`` grades a member under a deck's gravity load."""
    if record.kind in _DECK_KINDS:
        return True
    plan, mine = getattr(ctx, "plan", None), {record.key, *record.element_tags}
    if record.kind == "girder_footing":  # it tags a floor only where that floor is a deck
        return any(getattr(plan.by_tag(tag), "service", None) == "deck" for tag in mine)
    if record.kind == "lateral_system":
        return any(q.name.endswith(f".{DECK_LIVE_INPUT}") for q in record.inputs)
    if record.kind not in _COLUMN_KINDS and record.kind != "retaining_wall":
        return False
    from typehaus.engineering.pier_basis import cast_piers

    def on_it(tag: str) -> bool:
        if record.kind == "retaining_wall":  # the columns standing on the wall load it
            return getattr(plan.by_tag(tag), "supported_by", None) in mine
        return tag in mine

    return any(pier.deck_live_effective_lb > 0.0 and on_it(pier.tag)
               for pier in cast_piers(ctx))  # type: ignore[arg-type]


def with_deck_snow(record: EngineeringRecord, ctx: object) -> EngineeringRecord:
    """``record`` with its snow basis, or INCOMPLETE naming the one it needs. One already over
    on its live load stays OVER."""
    if record.status is Status.NO_CALC or not carries_deck(record, ctx):
        return record
    basis, gap = snow_basis(ctx), snow_gap(ctx)
    record = replace(
        record, inputs=(*record.inputs, *(snow_inputs(ctx) if record.inputs else ())),
        bases=(*((basis,) if basis else ()), *record.bases),
        not_covered=(*record.not_covered,
                     EXCLUDED if structural_input(ctx, "deck_snow_excluded") else UNGRADED))
    if gap is None:
        return record
    return replace(record, missing=(*record.missing, gap), status=(
        Status.OVER if record.status is Status.OVER else Status.INCOMPLETE))


def deck_basis_text(ctx: object) -> str:
    """The criteria page's deck paragraph: the loads, the balanced snow the house compared them
    with, what the joist table was read at, and its own words where it excludes snow."""
    text = f"Deck members are graded at {LOADS}; {_NO_PATH}."
    balanced = structural_input(ctx, "deck_balanced_snow_psf")
    if balanced is not None:
        side = "above" if balanced > DECK_LIVE_LOAD_PSF else "not above"
        text += (f" Comparison only, applied to no member: ASCE 7-16 §7.3 balanced flat-roof "
                 f"snow at the site's ground snow would be {balanced:g} psf, {side} the "
                 f"{DECK_LIVE_LOAD_PSF:g} psf live load.")
    screen = structural_input(ctx, "deck_snow_psf")
    if screen is not None:
        governs = ("under the table's {0:g} psf live, so the live load governs there" if
                   screen <= DECK_LIVE_LOAD_PSF else "past the table's {0:g} psf live"
                   ).format(DECK_LIVE_LOAD_PSF)
        text += (f" (The joist-span table screen, IRC Table R507.6, reads a {screen:g} psf "
                 f"figure from the house's preferences: it is {governs}. It is a screen, not a "
                 f"design snow.)")
    if basis := snow_basis(ctx):
        text += f" The owner's stated basis: {basis.statement}"
    if gap := snow_gap(ctx):
        text += f" OPEN: {gap}."
    return text
