"""Each panel's 120.82 feeder demand beside the breaker that protects it.

One reading for ``electrical.panel_feeder_load`` and E-601, so the finding and the sheet
state the same demand over the same circuits against the same rating.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff.service_load import service_load_summary


@dataclass(frozen=True)
class PanelFeeder:
    panel: str
    demand_amps: float
    #: Its circuits plus those of every subpanel its feeders supply.
    circuits: int
    #: The panel's own main (``service_amps`` on a PANEL type).
    main_amps: float
    #: The upstream breaker, where the panel names its feeder circuit.
    feeder_amps: float | None
    feeder_circuit: str | None
    #: Circuits whose load nobody states, so ``demand_amps`` leaves them out.
    unstated: tuple[str, ...] = ()
    #: No main of its own: ``main_amps`` is then the breaker ahead of it.
    main_lugs: bool = False

    @property
    def limit_amps(self) -> float:
        """The tighter of the main and the feeder breaker."""
        return min(self.main_amps, self.main_amps if self.feeder_amps is None else self.feeder_amps)


def panel_feeders(model: ResolvedModel) -> list[PanelFeeder]:
    """One row per panel whose type states a main; empty where none does."""
    library = model.plan.library
    types = {t.tag: t for t in library.electrical_device_types}
    panels = {e.tag: e for e in model.plan.all_elements()
              if e.element_kind == "ElectricalDevice" and e.kind.value == "panel"}
    circuits = {c.tag: c for c in library.circuits}
    by_panel: dict[str, set[str]] = {}
    for circuit in library.circuits:
        by_panel.setdefault(circuit.panel_ref, set()).add(circuit.tag)
    fed_by = {tag: circuits[e.circuit] for tag, e in panels.items()
              if getattr(e, "circuit", None) in circuits}

    def served(panel: str, seen: frozenset[str] = frozenset()) -> frozenset[str]:
        tags = frozenset(by_panel.get(panel, ()))
        for sub, feeder in fed_by.items():
            if feeder.panel_ref == panel and sub not in seen:
                tags |= served(sub, seen | {panel})
        return tags

    rows = []
    for panel in sorted(by_panel):
        product = types.get(getattr(panels.get(panel), "type_ref", "") or "")
        main = getattr(product, "service_amps", None)
        if main is None:
            continue
        tags = served(panel)
        feeder = fed_by.get(panel)
        summary = service_load_summary(model, circuit_tags=tags)
        rows.append(PanelFeeder(
            panel, float(summary["demand_amps"]), len(tags), float(main),  # type: ignore[arg-type]
            None if feeder is None else float(feeder.breaker_amps),
            None if feeder is None else feeder.tag,
            tuple(summary["unstated_circuits"]),  # type: ignore[arg-type]
            bool(getattr(product, "main_lugs", False))))
    return rows
