"""Read-only engineering calculations over the current in-memory model."""

from typing import Any
from weakref import WeakKeyDictionary

from typehaus.checks import build_context_from_model
from typehaus.findings import HouseInputError
from typehaus.handover.calculation_report import CalculationReportCache
from typehaus.server.variant_views import VariantView


def register_engineering_routes(app: Any, house_dep: Any) -> None:
    from fastapi.responses import JSONResponse

    # One report each, so the base house's and a variant's do not evict each other in turn.
    caches: WeakKeyDictionary[Any, CalculationReportCache] = WeakKeyDictionary()
    base_reports = CalculationReportCache()

    @app.get("/reports/engineering")
    def get_engineering_calculations(state=house_dep) -> Any:
        # Capture model, revision, preferences and register together. Arithmetic runs
        # outside the edit lock, like the background checks over their resolved snapshot.
        with state._lock:
            if state.model is None:
                return JSONResponse({"error": "model does not resolve"}, status_code=409)
            revision = state.revision()
            try:
                ctx = build_context_from_model(
                    state.model, state._resolve_findings, state.house_dir)
            except (OSError, ValueError) as exc:
                return JSONResponse({"error": str(exc)}, status_code=422)
        notes = frozenset(p.name for p in (state.house_dir / "notes").glob("*.md"))
        reports = (caches.setdefault(state, CalculationReportCache())
                   if isinstance(state, VariantView) else base_reports)
        try:
            return JSONResponse(reports.get(ctx, revision, state.house_dir.name, notes))
        except HouseInputError as exc:   # a preference only the calculations read
            return JSONResponse({"error": str(exc)}, status_code=422)
