"""The reads that answer for the house as drawn or with variants picked (``?variants=a,b``).

``house`` is the :class:`ProjectState` or a :class:`VariantView`; both carry
``model``, ``provenance``, ``preferences``, ``revision()`` and ``findings_json()``. Anything that
records work or prints a permit set reads the base house and lives elsewhere.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
from weakref import WeakKeyDictionary

from typehaus.server.model_response import ModelResponse


def register_read_routes(app: Any, state: Any, house_dep: Any) -> None:
    from fastapi import Request
    from fastapi.responses import FileResponse, JSONResponse, Response

    responses: WeakKeyDictionary[Any, ModelResponse] = WeakKeyDictionary()
    base_response = ModelResponse()

    def get_model(request, house=house_dep) -> Any:
        answer = (base_response if house is state
                  else responses.setdefault(house, ModelResponse()))
        body, headers = answer.body(
            house.model_json_bytes(), request.headers.get("accept-encoding", ""),
            request.client.host if request.client else None)
        return Response(body, media_type="application/json", headers=headers)

    # The deferred-import ForwardRef trap `events` in app.py explains: bind the class itself.
    get_model.__annotations__["request"] = Request
    app.get("/model")(get_model)

    def unresolved() -> Any:
        return JSONResponse({"error": "model does not resolve"}, status_code=409)

    @app.get("/model/rebar")
    def get_model_rebar(house=house_dep) -> Any:
        """Every laid-out bar (decision #75), fetched lazily — see server/model_json_rebar."""
        from typehaus.server.model_json_rebar import rebar_bars_json

        if house.model is None:
            return unresolved()
        return JSONResponse(rebar_bars_json(house.model, house.provenance))

    @app.get("/checks")
    def get_checks(house=house_dep) -> Any:
        return JSONResponse({"findings": house.findings_json(), "notRun": house.not_run})

    @app.get("/details")
    def get_details(house=house_dep) -> Any:
        from typehaus.emit.draw.details import detail_index

        if house.model is None:
            return unresolved()
        return JSONResponse({"details": detail_index(house.model)})

    @app.get("/detail")
    def get_detail(key: str, house=house_dep) -> Any:  # key carries '|'/':', so a query param
        from typehaus.emit.draw.details import detail_payload

        if house.model is None:
            return unresolved()
        payload = detail_payload(house.model, key)
        if payload is None:
            return JSONResponse({"error": f"no detail {key!r}"}, status_code=404)
        return JSONResponse(payload)

    @app.get("/bom")
    def get_bom(house=house_dep) -> Any:
        """The bill of materials as ``bill_of_materials`` builds it, less its private row marks.

        Served raw rather than remapped, so the browser keeps no BOM of its own: one
        implementation, one set of numbers.
        """
        from typehaus.takeoff.bom import bill_of_materials
        from typehaus.takeoff.solid_sections import exported

        if house.model is None:
            return unresolved()
        return JSONResponse(exported(bill_of_materials(
            house.model, preferences=house.preferences)))

    base_estimate: dict[str, Any] = {}  # {"key": …, "estimate": …} of the last comparison

    @app.get("/costs")
    def get_costs(house=house_dep) -> Any:
        """The cost-tracking payload: BOM join, price estimate, entries, extras, staleness.

        Re-read per request (prices.toml/costs.toml are hand-editable) and deliberately
        outside the PatchOp/undo journal — paying a bill is not a plan edit. With variants
        picked, ``versus_base`` is the change from the house as drawn.
        """
        from typehaus.diff.variant_costs import house_estimate, pricing_key, versus_base
        from typehaus.server.costs_api import CostsRequestError, build_costs_payload

        # Revision before model: a rebuild between the two leaves a key nothing asks for again.
        revision = state.revision()
        base = state.model
        if house.model is None or base is None:
            return unresolved()
        try:
            payload = build_costs_payload(house.model, state.house_dir)
        except CostsRequestError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)
        if house is not state:
            key = (revision, pricing_key(state.house_dir))
            known = dict(base_estimate)
            if known.get("key") != key:
                known = {"key": key, "estimate": house_estimate(base, state.house_dir)}
                base_estimate.update(known)
            payload["versus_base"] = versus_base(known["estimate"], payload["estimate"])
        return JSONResponse(payload)

    @app.get("/model.ifc")
    def get_ifc(house=house_dep) -> Any:
        out = _out_dir(state, house) / "model.ifc"
        if house.model is None:
            return unresolved()
        try:
            from typehaus.emit.ifc import emit_ifc

            out.parent.mkdir(parents=True, exist_ok=True)
            emit_ifc(house.model, out, lod="core")
        except RuntimeError as exc:  # ifcopenshell absent
            return JSONResponse({"error": str(exc)}, status_code=503)
        return FileResponse(out, media_type="application/x-step")

    # Revision each model.glb on disk was emitted from, so a repeat request for an unchanged
    # model serves the file instead of re-running the whole emitter.
    emitted_glb: dict[Path, str] = {}

    @app.get("/model.glb")
    def get_glb(house=house_dep) -> Any:
        out = _out_dir(state, house) / "model.glb"
        if house.model is None:
            return unresolved()
        from typehaus.emit.gltf import emit_glb

        revision = house.revision()
        # is_file() as well as the revision: `haus build` and hand-cleaning out/ both remove
        # the artifact without touching the revision.
        if emitted_glb.get(out) != revision or not out.is_file():
            out.parent.mkdir(parents=True, exist_ok=True)
            emit_glb(house.model, out)
            emitted_glb[out] = revision
        return FileResponse(out, media_type="model/gltf-binary")


def _out_dir(state: Any, house: Any) -> Path:
    return state.house_dir / "out" if house is state else house.out_dir
