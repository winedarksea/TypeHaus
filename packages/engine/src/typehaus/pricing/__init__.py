"""A house's own prices joined to its bill of materials: the files, the join and the bid ladder.

``price_file`` and ``price_sheets`` read the files, ``prices`` prices BOM rows, ``cost_model``
runs waste to tax. The engine ships no price data.

Its place is beside ``takeoff``, above ``emit``'s trade tables: the join names its lines with
takeoff's labels, sections and cost codes, and takeoff's money readers (``costs``, ``tasks``,
``runs``, ``bom_walk``, ``bid_*``) read prices and ``ESTIMATE_PLANS`` back. It imports nothing
from ``cli`` or ``server`` (``tests/test_package_leaves.py``), so the offline PWA can price
without Typer.
"""
