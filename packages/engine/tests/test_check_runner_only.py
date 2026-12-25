"""``run_checks(..., only=)`` and the run-scoped ``registry.shared`` memo."""

from __future__ import annotations

import re
from dataclasses import replace
from pathlib import Path

import pytest

from typehaus.checks.registry import Tier, registered, run_checks, shared


def test_only_runs_just_the_named_checks(catlin_ctx) -> None:
    report = run_checks(catlin_ctx, Tier.CODE, only="code.site_setback")
    assert report.ran == ("code.site_setback",)
    assert {f.check_id for f in report.findings} == {"code.site_setback"}


def test_only_takes_several_ids_and_keeps_registry_order(catlin_ctx) -> None:
    ids = [cid for cid, _ in registered(Tier.CODE)][:3]
    report = run_checks(catlin_ctx, Tier.CODE, only=reversed(ids))
    assert report.ran == tuple(ids)


def test_only_rejects_an_unregistered_id(catlin_ctx) -> None:
    """A typo would otherwise make every ``assert not matched`` pass without running."""
    with pytest.raises(ValueError, match="code.site_setbak"):
        run_checks(catlin_ctx, Tier.CODE, only="code.site_setbak")


def test_only_rejects_an_id_from_another_tier(catlin_ctx) -> None:
    advisory = next(cid for cid, _ in registered(Tier.ADVISORY))
    with pytest.raises(ValueError, match=advisory):
        run_checks(catlin_ctx, Tier.CODE, only=advisory)


def test_shared_is_a_plain_call_outside_a_run(catlin_ctx) -> None:
    calls: list[int] = []
    for _ in range(2):
        shared(catlin_ctx, "k", lambda: calls.append(1))
    assert len(calls) == 2


def test_shared_computes_once_per_run_and_forgets_after(catlin_ctx, monkeypatch) -> None:
    import typehaus.checks.registry as registry

    calls: list[int] = []

    def probe(ctx):
        for _ in range(3):
            shared(ctx, "probe", lambda: calls.append(1))
        return []

    monkeypatch.setitem(registry._REGISTRY, Tier.CODE, [("probe.one", probe),
                                                         ("probe.two", probe)])
    run_checks(catlin_ctx, Tier.CODE)
    assert len(calls) == 1
    run_checks(catlin_ctx, Tier.CODE)
    assert len(calls) == 2


def test_a_crashed_check_is_one_blocking_finding_not_a_lost_report(
    catlin_ctx, monkeypatch,
) -> None:
    import typehaus.checks.registry as registry
    from typehaus.checks import evaluate_permit_checklist
    from typehaus.findings import Result, Severity, passed

    def crash(ctx):
        raise TypeError("no such thing")

    monkeypatch.setitem(registry._REGISTRY, Tier.CODE, [
        ("probe.crash", crash), ("probe.after", lambda ctx: [passed("probe.after", "ran")])])
    with pytest.raises(TypeError):  # this suite's own setting: a crash still fails CI
        run_checks(catlin_ctx, Tier.CODE)

    monkeypatch.delenv("TYPEHAUS_RAISE_CHECK_CRASHES")
    report = run_checks(catlin_ctx, Tier.CODE)
    found = {f.check_id: f for f in report.findings if f.check_id.startswith("probe.")}
    assert found["probe.after"].result is Result.PASS
    crashed = found["probe.crash"]
    assert (crashed.result, crashed.severity) == (Result.FAIL, Severity.ERROR)
    assert "TypeError: no such thing" in crashed.message
    integrity = evaluate_permit_checklist(report, catlin_ctx.profile).items[-1]
    assert (integrity.result, integrity.detail) == (
        Result.FAIL, f"probe.crash: {crashed.message}")


def test_a_refused_house_file_is_not_a_crash_per_check(catlin_ctx, monkeypatch) -> None:
    import typehaus.checks.registry as registry
    from typehaus.findings import HouseInputError

    def refuse(ctx):
        raise HouseInputError("preferences.toml: no such key")

    monkeypatch.setitem(registry._REGISTRY, Tier.CODE, [("probe.a", refuse), ("probe.b", refuse)])
    monkeypatch.delenv("TYPEHAUS_RAISE_CHECK_CRASHES")
    with pytest.raises(HouseInputError, match="no such key"):
        run_checks(catlin_ctx, Tier.CODE)


def test_every_id_the_resolver_raises_is_declared() -> None:
    import typehaus.resolve
    from typehaus.checks.unregistered_ids import UNREGISTERED_IDS

    literal = re.compile(r'"((?:integrity|structural|electrical|mep|resolve)\.[a-z0-9_]+)"')
    raised = {found for path in Path(typehaus.resolve.__file__).parent.rglob("*.py")
              for found in literal.findall(path.read_text())}
    assert raised - {cid for cid, _fn in registered()} - UNREGISTERED_IDS == set()


def test_suppress_reaches_resolve_findings_and_a_misspelled_id_is_reported(catlin_ctx) -> None:
    from typehaus.findings import Result, Severity, advisory

    def swing(tag: str):
        return advisory("integrity.door_swing_conflict", "meets", (tag,), Result.UNKNOWN)

    ctx = replace(
        catlin_ctx, resolve_findings=[swing("D-1"), swing("D-2")],
        preferences=replace(catlin_ctx.preferences, suppressed=frozenset({
            "integrity.door_swing_conflict:D-1", "code.site_setbak:SITE"})))
    findings = run_checks(ctx, Tier.INTEGRITY).findings
    assert [f.element_tags for f in findings
            if f.check_id == "integrity.door_swing_conflict"] == [("D-2",)]
    (bad,) = [f for f in findings if f.check_id == "integrity.unknown_suppression"]
    assert (bad.result, bad.severity) == (Result.FAIL, Severity.WARN)
    assert "code.site_setbak:SITE" in bad.message and "code.site_setback" in bad.fix_hint
