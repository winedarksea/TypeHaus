"""Minnesota's permit checklist: the model codes' lines, cited as the state words them.

Minn. R. 1309.0010 subp. 3 strikes the IRC's mechanical and plumbing chapters (3.D: ch. 25-33),
so those lines cite the state's plumbing and mechanical codes, which adopt the UPC and the IMC.
"""

from __future__ import annotations

from dataclasses import replace

from typehaus.jurisdictions.minnesota.citations import CITATIONS
from typehaus.jurisdictions.model_2018 import MODEL_2018
from typehaus.jurisdictions.profile import PermitItemSpec

#: The lines a state rule adds to or answers alone, with all they cite.
_REFS: dict[str, tuple[str, ...]] = {
    # 0.02 cfm/sf + 15 cfm per (bedroom + 1), half of it continuous: neither ASHRAE 62.2's
    # arithmetic nor the IRC's.
    "Whole-house ventilation rate": ("MN 1322 R403.5",),
    "Frame-wall interior vapour retarder": ("Minn. R. 1309.0702",),
    "Envelope air-leakage target": ("IRC N1102.4.1.2", "MN Rules 1322"),
    "Foundation wall top restraint": ("Minn. R. 1309.0404",),
    # Subp. 1 deletes R406.1 whole, so the state's rule is cited and not the IRC's.
    "Foundation drainage and waterproofing": ("IRC R405.1", "Minn. R. 1309.0406"),
    "Passive radon control system": ("MN Rules 1303.2400-.2402",),
    "Aggregate vent area": ("MN Plumbing Code (ch. 4714) 904.1 (4714.0050, unamended)",),
    "Duct and plenum insulation": ("MN Rules 1322.0403 Table R403.2.1",),
    "Vent terminal clearances": ("IFGC 503.8", "Minn. R. 1322.0403 R403.5.11"),
    "Kitchen makeup air": ("Minn. R. 1346.0501 Table 501.4.1",),
}

_WORDS = replace(MODEL_2018, citations=CITATIONS)

PERMIT_ITEMS: tuple[PermitItemSpec, ...] = tuple(
    replace(item, code_refs=_REFS.get(item.label) or tuple(map(_WORDS.cite, item.code_refs)))
    for item in MODEL_2018.permit_items)

if unknown := _REFS.keys() - {item.label for item in PERMIT_ITEMS}:
    raise ValueError(f"no checklist line is named {', '.join(sorted(unknown))}")
