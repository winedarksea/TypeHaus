"""A short, unscaled house summary on US Letter, independent of the permit set."""

from __future__ import annotations

from datetime import date
from functools import partial
from io import BytesIO
from pathlib import Path

from typehaus.emit.draw.summary.floors import floor_page
from typehaus.emit.draw.summary.page import LETTER, page
from typehaus.emit.draw.summary.views import elevations_page, section_page, site_page
from typehaus.emit.draw.view_titles import storey_name
from typehaus.resolve.conditioned_area import conditioned_floor_area
from typehaus.resolve.model import ResolvedModel


def write_house_summary(model: ResolvedModel, destination: Path) -> Path:
    """Redraw the current model at reading size, even during design before permit checks."""
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.figure import Figure

    areas = conditioned_floor_area(model)
    floors = {level.storey: level.area_ft2 for level in areas.storeys if level.area_ft2 > 0}
    levels = [s for s, _ in model.plan.levels() if s.tag in floors]
    if not levels:
        raise ValueError("A house summary needs a conditioned floor")
    project = model.plan.project.name
    today = date.today().isoformat()
    ordered = {s.tag: floors[s.tag] for s in levels}
    pages = [(project, "Site plan", partial(site_page, model=model, floors=ordered))]
    for level in levels:
        pages.append((storey_name(level.tag), "Floor plan", partial(
            floor_page, house=model, storey=level.tag, area=floors[level.tag])))
    pages.extend([
        ("Exterior elevations", "", partial(elevations_page, model=model)),
        ("Roof to foundation", "Building section", partial(section_page, model=model)),
    ])
    stream = BytesIO()
    with PdfPages(stream, metadata={"Title": f"{project} | House summary"}) as pdf:
        for number, (title, topic, draw) in enumerate(pages, 1):
            fig = Figure(figsize=LETTER)
            ax = page(fig, project, title, topic, number, len(pages), today)
            draw(fig, ax)
            pdf.savefig(fig)
            fig.clear()
    destination.parent.mkdir(exist_ok=True, parents=True)
    destination.write_bytes(stream.getvalue())
    return destination
