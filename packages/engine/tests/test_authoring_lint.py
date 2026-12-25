"""A house reads engine geometry through ``typehaus.authoring`` only."""

import ast
from pathlib import Path

HOUSES = Path(__file__).resolve().parents[3] / "houses"


def test_no_house_plan_or_params_file_imports_the_resolver():
    offenders = []
    for path in [*HOUSES.glob("*/plan/**/*.py"), *HOUSES.glob("*/params/**/*.py")]:
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.ImportFrom):
                names = [f"{node.module}.{a.name}" for a in node.names]
            elif isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            else:
                continue
            if any(n == "typehaus.resolve" or n.startswith("typehaus.resolve.") for n in names):
                offenders.append(f"{path.relative_to(HOUSES)}:{node.lineno}")
    assert offenders == []
