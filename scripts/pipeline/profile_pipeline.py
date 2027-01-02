"""Run the profile build pipeline."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from scripts.contracts import (
    FIXTURE_SOURCE_KIND,
    LIVE_SOURCE_KIND,
    PUBLICATION_HOLD_PRECEDENCE,
    ProfileGenerationIdentityError,
    build_generation_identity,
    canonical_digest,
    dirty_generator_source_paths,
)
from scripts.pipeline.collect_data import collect_profile_data
from scripts.pipeline.collect_data import CollectedProfileData
from scripts.pipeline.compute_metrics import admit_repository_population, compute_profile_model
from scripts.pipeline.render_outputs import (
    _public_dashboard_data,
    ensure_output_dirs,
    generate_assets,
    render_readme,
    write_artifact_manifest,
    write_dashboard_json,
)


@dataclass(frozen=True)
class PublicationSubject:
    """The facts one publication decision is made from.

    A subject is either the candidate this run just computed or a stored artifact
    set recomputed from its own manifest and payloads. Nothing else may reach the
    evaluator, so a held candidate can never mark a stored set unpublishable and a
    stored set can never license unwritten candidate bytes.
    """

    subject: str
    source_kind: str
    private_inventory_status: str
    contribution_currentness: str
    metric_family_statuses: tuple[tuple[str, str], ...] = ()
    unqualified_partial_consumers: tuple[str, ...] = ()
    provider_hold_reasons: tuple[str, ...] = ()
    artifact_errors: tuple[str, ...] = ()
    unavailable_observation_families: tuple[str, ...] = ()


@dataclass(frozen=True)
class PublicationDecision:
    state: str
    reasons: tuple[str, ...] = ()
    subject: str = "candidate_generation"
    errors: tuple[str, ...] = ()
    unavailable_observation_families: tuple[str, ...] = ()

    @property
    def allows_canonical_publication(self) -> bool:
        """Only a READY set may be uploaded, auto-committed, or deployed."""
        return self.state == "READY"

    @property
    def writes_local_artifacts(self) -> bool:
        """Fixture output stays locally inspectable; every other hold retains bytes.

        A nonlive run is barred from canonical publication but is a legitimate
        local development surface, so it still writes its own output root. A live
        hold or an invalid set writes nothing, which is what preserves the last
        accepted canonical artifacts.
        """
        return self.state in {"READY", "HOLD_NONLIVE_SOURCE"}

    @property
    def allows_canonical_writes(self) -> bool:
        return self.allows_canonical_publication

    @property
    def ready(self) -> bool:
        return self.allows_canonical_publication

    def __bool__(self) -> bool:
        return self.allows_canonical_publication

    def describe(self) -> str:
        reasons = ", ".join(self.reasons) if self.reasons else "none"
        unavailable = ("; unavailable observations: " + ", ".join(self.unavailable_observation_families)
                       if self.unavailable_observation_families else "")
        return f"{self.state} (subject: {self.subject}; reasons: {reasons}{unavailable})"


def evaluate_profile_publication(subject: PublicationSubject) -> PublicationDecision:
    """The one publication decision, applied to one explicitly bound subject.

    Readiness is evidence, never a repository count: an exact zero population is
    as publishable as a large one, and a positive public count proves nothing
    about the private population.
    """
    if subject.artifact_errors:
        return PublicationDecision(
            state="ERROR_INVALID_ARTIFACT_SET",
            reasons=("INVALID_ARTIFACT_SET",),
            subject=subject.subject,
            errors=tuple(subject.artifact_errors),
        )

    family_statuses = dict(subject.metric_family_statuses)
    if subject.private_inventory_status == "exact":
        contradictions = tuple(
            metric
            for metric, status in sorted(family_statuses.items())
            if status == "unavailable"
        )
        if contradictions:
            return PublicationDecision(
                state="ERROR_INVALID_ARTIFACT_SET",
                reasons=("CONTRADICTORY_METRIC_COMPLETENESS",),
                subject=subject.subject,
                errors=tuple(
                    f"{metric} is unavailable while the repository inventory is exact"
                    for metric in contradictions
                ),
            )

    if subject.unqualified_partial_consumers:
        return PublicationDecision(
            state="ERROR_INVALID_ARTIFACT_SET",
            reasons=("UNQUALIFIED_PARTIAL_METRIC",),
            subject=subject.subject,
            errors=tuple(
                f"{metric} is partial but reaches a consumer without that qualification"
                for metric in subject.unqualified_partial_consumers
            ),
        )

    reasons: list[str] = []
    if subject.source_kind != "github-api":
        reasons.append("NONLIVE_SOURCE")
    if subject.private_inventory_status != "exact":
        reasons.append("INCOMPLETE_PRIVATE_EVIDENCE")
    if subject.contribution_currentness != "current":
        reasons.append("NONCURRENT_CONTRIBUTIONS")
    if subject.unavailable_observation_families:
        reasons.append("UNAVAILABLE_OBSERVATIONS")
    if not reasons:
        return PublicationDecision(state="READY", subject=subject.subject)

    # Every reason is retained; only the displayed state follows the precedence.
    state = next(
        hold for hold in PUBLICATION_HOLD_PRECEDENCE if hold.removeprefix("HOLD_") in reasons
    )
    return PublicationDecision(
        state=state, reasons=tuple(reasons), subject=subject.subject,
        unavailable_observation_families=subject.unavailable_observation_families,
    )


def _unavailable_observation_families(data: object) -> tuple[str, ...]:
    """Require observations, not positive activity or complete sampled history.

    Discovery can fail before any CI request is selected. Checking only failed
    requests therefore misses a wholly unavailable sample. Both publication
    subjects check the normalized evidence that actually reaches the web and
    summary consumers, including successful empty results.
    """
    def mapping(value):
        return value if isinstance(value, dict) else {}

    def count(value):
        return type(value) is int and value >= 0

    data = mapping(data)
    unavailable = set()
    for view in (data, mapping(data.get("dashboard_summary"))):
        ci = mapping(view.get("ci_timeline"))
        owner = ci.get("owner")
        rows = ci.get("repositories")
        ci_observed = (
            ci.get("schema") == "profile-ci-timeline/v1"
            and ci.get("status") in {"available", "partial"}
            and isinstance(owner, str) and bool(owner)
            and isinstance(rows, list)
            and any(isinstance(row, dict)
                    and row.get("status") in {"available", "partial", "empty"}
                    and count(row.get("observed_runs"))
                    and isinstance(row.get("repository"), str)
                    and row["repository"].split("/", 1)[0].casefold() == owner.casefold()
                    for row in rows)
        )
        if not ci_observed:
            unavailable.add("ci_activity")

        activity = mapping(view.get("activity_analytics"))
        project = mapping(activity.get("project_activity"))
        rows = project.get("rows")
        project_observed = (
            activity.get("schema") == "profile-activity-analytics/v1"
            and project.get("schema") == "profile-project-activity/v1"
            and isinstance(rows, list)
            and ((project.get("status") == "ok" and project.get("complete") is True)
                 or (project.get("status") == "partial"
                     and any(isinstance(row, dict) and row.get("status") in {"ok", "partial"}
                             for row in rows)))
        )
        if not project_observed:
            unavailable.add("project_activity")

        code = mapping(activity.get("code_changes"))
        selection = mapping(code.get("selection"))
        no_selected_branch = (
            project_observed and project.get("complete") is True
            and selection.get("status") == "ok" and selection.get("complete") is True
            and selection.get("occurred_at") is None
        )
        code_observed = (code.get("status") in {"ok", "partial"}
                         and count(code.get("additions")) and count(code.get("deletions")))
        if not code_observed and not no_selected_branch:
            unavailable.add("code_changes")
    return tuple(sorted(unavailable))


def candidate_publication_subject(
    model: dict,
    *,
    source_kind: str,
) -> PublicationSubject:
    """Bind the just-computed candidate facts, including provider hold reasons."""
    data_quality = model.get("data_quality") or {}
    data_scope = model.get("data_scope") or {}
    statuses = data_quality.get("metric_statuses") or {}
    scopes = data_scope.get("metric_scopes") or {}
    provider_hold_reasons = tuple(
        model.get("publication_hold_reasons")
        or data_quality.get("publication_hold_reasons")
        or ()
    )
    return PublicationSubject(
        subject="candidate_generation",
        source_kind=source_kind,
        private_inventory_status=str(data_quality.get("private_aggregate_status", "unavailable")),
        contribution_currentness=(
            "current" if "NONCURRENT_CONTRIBUTIONS" not in provider_hold_reasons
            and _current_contribution_calendar(model.get("dashboard_data"))
            and _consistent_profile_contributions(model.get("dashboard_data")) else "noncurrent"
        ),
        metric_family_statuses=tuple(sorted((str(k), str(v)) for k, v in statuses.items())),
        unqualified_partial_consumers=_unqualified_partial_metrics(statuses, scopes),
        provider_hold_reasons=provider_hold_reasons,
        unavailable_observation_families=_unavailable_observation_families(model.get("dashboard_data")),
    )


def stored_publication_subject(
    manifest: dict,
    snapshot: dict,
    *,
    artifact_errors: tuple[str, ...] = (),
) -> PublicationSubject:
    """Bind the stored artifact set's own recorded facts. No provider is queried."""
    data_quality = snapshot.get("data_quality") or {} if isinstance(snapshot, dict) else {}
    data_scope = snapshot.get("data_scope") or {} if isinstance(snapshot, dict) else {}
    statuses = data_quality.get("metric_statuses") or {}
    scopes = data_scope.get("metric_scopes") or {}
    provider_hold_reasons = tuple(data_quality.get("publication_hold_reasons") or ())
    return PublicationSubject(
        subject="stored_artifact_set",
        source_kind=str((manifest or {}).get("source_kind", "")),
        private_inventory_status=str(data_quality.get("private_aggregate_status", "unavailable")),
        contribution_currentness=(
            "current" if "NONCURRENT_CONTRIBUTIONS" not in provider_hold_reasons
            and _current_contribution_calendar(snapshot)
            and _consistent_profile_contributions(snapshot) else "noncurrent"
        ),
        metric_family_statuses=tuple(sorted((str(k), str(v)) for k, v in statuses.items())),
        unqualified_partial_consumers=_unqualified_partial_metrics(statuses, scopes),
        provider_hold_reasons=provider_hold_reasons,
        artifact_errors=tuple(artifact_errors),
        unavailable_observation_families=_unavailable_observation_families(snapshot),
    )


def _consistent_profile_contributions(data: object) -> bool:
    """Check the headline independently; missing evidence must display unavailable."""
    from scripts.github.github_client import validate_provider_observation, profile_contributions_from_calendar, _NATIVE_CALENDAR_SOURCE
    from scripts.contracts.dashboard_summary import profile_contribution_fact
    try:
        observation = data.get("profile_contributions_observation")
        value = data["snapshot"].get("github_profile_contributions")
        facts = [row for row in data["dashboard_summary"]["facts"]
                 if row.get("metric_id") == "profile.contributions"]
        # Older stored artifacts may not carry this metric at all.
        if observation is None and value is None and not facts:
            return True
        if observation is not None and (not validate_provider_observation(observation)
                or observation.get("metric_id") != "github_profile_contributions"):
            return False
        provenance = data.get("data_quality", {}).get("metric_provenance", {}).get("last_year_contributions", {})
        if provenance.get("source_metric_id") == _NATIVE_CALENDAR_SOURCE and provenance.get("status") == "ok":
            calendar = data["contribution_calendar"]
            native = {**provenance, "value": {"total": calendar["total"],
                "days": [dict(row) for week in calendar["weeks"] for row in week],
                "calendar_start": calendar.get("calendar_start"), "calendar_end": calendar.get("calendar_end")}}
            if observation != profile_contributions_from_calendar(native):
                return False
        expected_value = observation["value"] if observation and observation["status"] == "ok" else None
        if type(value) is not type(expected_value) or value != expected_value:
            return False
        return facts == [profile_contribution_fact(observation, value)]
    except (AttributeError, KeyError, TypeError, ValueError):
        return False


def _current_contribution_calendar(data: object) -> bool:
    """Require the same recorded evidence for candidate and stored publication.

    Rebuild the closed observation from its retained provenance and dated values.
    Missing metadata and absent hold reasons cannot certify a contribution total.
    Stored artifacts are checked against their own window, never today's clock.
    """
    from datetime import date, datetime
    from zoneinfo import ZoneInfo
    from scripts.contracts import profile_timezone_name
    from scripts.github.github_client import validate_provider_observation, profile_contributions_from_calendar, _NATIVE_CALENDAR_SOURCE
    from scripts.contracts.dashboard_summary import build_dashboard_summary
    from scripts.contracts.profile_contract import contribution_rhythm_errors

    if not isinstance(data, dict):
        return False
    try:
        quality = data["data_quality"]
        if "NONCURRENT_CONTRIBUTIONS" in quality.get("publication_hold_reasons", ()):
            return False
        calendar = data["contribution_calendar"]
        rows = [dict(row) for week in calendar["weeks"] for row in week]
        observation = {
            **quality["metric_provenance"]["last_year_contributions"],
            "value": {"total": calendar["total"], "days": rows,
                      **{key: calendar[key] for key in ("calendar_start", "calendar_end") if key in calendar}},
        }
        if (observation.get("metric_id") != "last_year_contributions"
                or observation.get("status") != "ok"
                or not validate_provider_observation(observation)):
            return False
        rows.sort(key=lambda row: row["date"])
        total = observation["value"]["total"]
        snapshot = data["snapshot"]
        if type(snapshot.get("last_year_contributions")) is not int or snapshot["last_year_contributions"] != total:
            return False
        native_calendar = observation.get("source_metric_id") == _NATIVE_CALENDAR_SOURCE
        if native_calendar and (data.get("profile_contributions_observation") != profile_contributions_from_calendar(observation)
                or snapshot.get("github_profile_contributions") != total):
            return False
        if native_calendar:
            from types import SimpleNamespace
            from scripts.pipeline.collect_data import _calendar_from_observation_value
            from scripts.pipeline.compute_metrics import _build_contribution_trend
            derived = _build_contribution_trend(SimpleNamespace(
                calendar=_calendar_from_observation_value(observation["value"]),
                metric_observations={"last_year_contributions": observation}))
            if (data["engineering"]["contribution_trend"] != derived
                    or data["dashboard_summary"]["weekly"]["model"] != derived):
                return False
        rhythm = data["contribution_rhythm"]
        if (contribution_rhythm_errors(rhythm) or rhythm.get("status") != "available"
                or rhythm.get("completeness") != "known"
                or rhythm["total"] != (sum(row["count"] for row in rows) if native_calendar else total)
                or rhythm["days_observed"] != len(rows)
                or rhythm["window_start"] != rows[0]["date"]
                or rhythm["window_end"] != rows[-1]["date"]):
            return False
        summary = data["dashboard_summary"]
        if (summary["calendar"]["status"] != "exact"
                or summary["calendar"]["days"] != rows):
            return False
        required = {"calendar.total", "calendar.active_days",
                    "calendar.current_streak", "calendar.longest_streak"}
        selected = [row for row in summary["facts"] if row.get("metric_id") in required]
        if len(selected) != len(required) or {row["metric_id"] for row in selected} != required:
            return False
        if any(type(row.get("value")) is not int or row["value"] < 0
               or row["quality"]["status"] != "exact" for row in selected):
            return False
        if type(snapshot.get("streak_days")) is not int:
            return False
        facts = {row["metric_id"]: row for row in selected}
        cutoff = facts["calendar.current_streak"].get("profile_date_cutoff")
        if type(cutoff) is not str:
            return False
        profile_date = date.fromisoformat(cutoff)
        if profile_date.isoformat() != cutoff:
            return False
        generated_at = data["generated_at"]
        if type(generated_at) is not str:
            return False
        generated = datetime.fromisoformat(generated_at.replace("Z", "+00:00"))
        if generated.tzinfo is None or generated.utcoffset() is None:
            return False
        if profile_date != generated.astimezone(ZoneInfo(profile_timezone_name())).date():
            return False
        # Reuse the fact owner: agreeing copied scalars cannot prove a dated run.
        expected = build_dashboard_summary({
            "snapshot": snapshot,
            "contribution_rhythm": rhythm,
            "data_quality": quality,
            "dashboard_data": {"contribution_calendar": calendar,
                               "profile_contributions_observation": data.get("profile_contributions_observation")},
        }, profile_date=profile_date, generated_at=generated)
        expected_facts = {row["metric_id"]: row for row in expected["facts"]
                          if row["metric_id"] in required}
        return summary["calendar"] == expected["calendar"] and facts == expected_facts
    except (AttributeError, KeyError, TypeError, ValueError, IndexError, OverflowError):
        return False


def _unqualified_partial_metrics(statuses: dict, scopes: dict) -> tuple[str, ...]:
    """Partial values are publishable only where the scope says they are partial."""
    return tuple(
        metric
        for metric, status in sorted(statuses.items())
        if status == "partial" and "partial" not in str(scopes.get(metric, "")).casefold()
    )


def _decision_allows_canonical_writes(decision: object) -> bool:
    for attribute in (
        "allows_canonical_publication",
        "allows_canonical_writes",
        "allows_effects",
        "ready",
        "publish",
        "allowed",
    ):
        value = getattr(decision, attribute, None)
        if isinstance(value, bool):
            return value
    return bool(decision)


def _decision_writes_local_artifacts(decision: object) -> bool:
    value = getattr(decision, "writes_local_artifacts", None)
    if isinstance(value, bool):
        return value
    return _decision_allows_canonical_writes(decision)


def refuse_dirty_generator_source() -> None:
    """A live artifact set may only be produced from committed generator bytes.

    Uncommitted source, an unstaged edit, or an untracked module under a generator
    input root cannot be identified by a recorded revision, so live generation
    stops before any output is written. Generated outputs are not generator source
    and are outside this census.
    """
    dirty = dirty_generator_source_paths()
    if dirty:
        raise ProfileGenerationIdentityError(
            "live profile generation requires clean generator inputs; uncommitted: "
            + ", ".join(sorted(dirty))
        )


def run_profile_pipeline_with_collected(
    collected: CollectedProfileData,
    logger=print,
    *,
    allow_network_calls: bool = True,
    source_kind: str | None = None,
) -> dict:
    """Compute one profile model and, when the decision allows it, write payloads.

    Live origin is the default, so it is also the default obligation: every run
    that is not an explicitly declared ``fixture`` run takes the generator-source
    census first — before admission, the model, the generation identity, and every
    writer. An omitted or ``None`` origin is a live run, not an exemption, so no
    caller can reach a writer with a live claim while generator input is dirty.
    Only an explicit ``fixture`` declaration opts out, because that output is
    local and never publishable.
    """
    if source_kind != FIXTURE_SOURCE_KIND:
        refuse_dirty_generator_source()
    bound_source_kind = source_kind or LIVE_SOURCE_KIND
    admit_repository_population(collected)
    model = compute_profile_model(
        collected,
        logger=logger,
        allow_network_calls=allow_network_calls,
    )
    generation = build_generation_identity(
        source_kind=bound_source_kind,
        generated_at=str(model["dashboard_data"].get("generated_at", "")),
        claim_input_digest=canonical_digest(_public_dashboard_data(model["dashboard_data"])),
    )
    decision = evaluate_profile_publication(
        candidate_publication_subject(model, source_kind=bound_source_kind)
    )
    artifact_set_written = _decision_writes_local_artifacts(decision)
    if artifact_set_written:
        ensure_output_dirs()
        generate_assets(collected, model, logger=logger, generation=generation)
        write_dashboard_json(model, logger=logger, generation=generation)
        render_readme(model, logger=logger, generation=generation)
    else:
        logger(f"  Canonical profile artifacts retained: {getattr(decision, 'state', decision)}")
    return {
        "collected": collected,
        "model": model,
        "generation": generation,
        "publication_decision": decision,
        "decision": decision,
        "artifact_set_written": artifact_set_written,
    }


def _seal_artifact_set(result: dict, logger=print) -> dict:
    """Close a complete generation by sealing the payloads it actually wrote."""
    if result.get("artifact_set_written"):
        write_artifact_manifest(result["generation"], logger=logger)
    return result


def run_profile_pipeline(logger=print) -> dict:
    # The census also runs here so a dirty source never triggers provider
    # collection; the shared writer re-asserts it for every live-origin path.
    refuse_dirty_generator_source()
    collected = collect_profile_data(logger=logger)
    result = run_profile_pipeline_with_collected(
        collected,
        logger=logger,
        allow_network_calls=True,
        source_kind=LIVE_SOURCE_KIND,
    )
    return _seal_artifact_set(result, logger=logger)


def run_profile_pipeline_from_fixture(fixture_path: str, logger=print) -> dict:
    payload = json.loads(Path(fixture_path).read_text(encoding="utf-8"))
    collected = CollectedProfileData(**payload)
    # The fixture front door declares its own origin; no caller may override it
    # into a live claim, and it never inherits one.
    result = run_profile_pipeline_with_collected(
        collected,
        logger=logger,
        allow_network_calls=False,
        source_kind=FIXTURE_SOURCE_KIND,
    )
    return _seal_artifact_set(result, logger=logger)
