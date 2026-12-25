"""Write the coordinated retaining-court study: layout, engineering, sizing and cost.

    .venv/bin/python houses/catlin/scripts/retaining_court_study.py [--out DIR]
"""

from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--house", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--out", type=Path,
                        help="default: <house>/out/retaining-court-study")
    args = parser.parse_args()

    from typehaus.analytical.retaining_court_coupled import analyse_coupled
    from typehaus.cli.retaining_court_costs import price_variants
    from typehaus.engineering.registry import EngineeringContext
    from typehaus.engineering.retaining_court.comparison import REFERENCE_LAYOUT
    from typehaus.engineering.retaining_court.inputs import CourtWallTags
    from typehaus.engineering.retaining_court.model_inputs import design_input_from_model
    from typehaus.engineering.retaining_court.report import write_study
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    root = args.house.resolve()
    output = args.out.resolve() if args.out else root / "out" / "retaining-court-study"

    # ** THIS COMMAND RESOLVED THE HOUSE AND THEN NEVER OPENED IT, UNTIL 2026-09-14. **
    # ``write_study`` ran off ``default_design_input()``'s literals, which disagreed with the
    # authored court — so the report described a wall nine inches shorter than the one being
    # built, and said nothing about it. The study is now driven from the same resolved model
    # the engineering register reads; what cannot be derived is printed as a gap.
    result = load_plan(root)
    if result.plan is None:
        print("the house does not load; the study needs the resolved model")
        for finding in result.findings[:10]:
            print(f"  {finding.message}")
        raise SystemExit(1)
    model, _ = resolve(result.plan)
    design, fell_back = design_input_from_model(
        EngineeringContext(plan=result.plan, model=model))
    priced = price_variants(root)
    report = write_study(output, design, fell_back,
                         costs=priced.lines if priced else None,
                         cost_source=priced.source if priced else None,
                         allowances=priced.allowances if priced else ())
    print(f"wrote {report} and five coordinated SVG sections")
    if priced is None:
        print("no prices.toml: every layout is reported unpriced")
    if fell_back:
        print(f"{len(fell_back)} input(s) kept a literal basis:")
        for item in fell_back:
            print(f"  {item}")
    else:
        print("every geometric input was read from the resolved model")

    # ** THE COUPLED FIVE-WALL SHELL MODEL HAD NO CALLER UNTIL 2026-09-18. **
    # ``analyse_coupled`` builds all five walls, their footings, the soil springs and the
    # balcony column loads as one shell model and solves it — or refuses, naming what it
    # wants. Both are reviewable; neither was reachable from any command, so the study
    # said nothing at all about the walls acting together. It is printed, never written:
    # a refusal is the honest answer here and it is not a deliverable.
    # A veneer beam ties the side walls only where the model has one (the brick face):
    # without it the walls' tags keep the placeholder.
    tie = design.geometry.walls.tie != CourtWallTags().tie
    coupled = analyse_coupled(design, REFERENCE_LAYOUT, include_veneer_tie=tie)
    if coupled.successful:
        print(
            f"coupled five-wall solve: vertical equilibrium error "
            f"{coupled.equilibrium_error:.2%}, maximum translation "
            f"{coupled.maximum_translation_in:.3f} in")
    else:
        print("the coupled five-wall solve is refused:")
        for item in coupled.unresolved:
            print(f"  {item}")


if __name__ == "__main__":
    main()
