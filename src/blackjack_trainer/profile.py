from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from enum import StrEnum
from importlib.resources import files
from pathlib import Path
from typing import Any, cast

import yaml


class ProfileValidationError(ValueError):
    """Raised when a Training Profile cannot be used safely."""


class RuleConfidence(StrEnum):
    OFFICIAL_VERIFIED = "OFFICIAL_VERIFIED"
    FIELD_OBSERVED = "FIELD_OBSERVED"
    PRODUCT_DEFAULT = "PRODUCT_DEFAULT"
    UNRESOLVED = "UNRESOLVED"


@dataclass(frozen=True)
class RuleSource:
    identifier: str
    title: str
    url: str


@dataclass(frozen=True)
class Rule:
    key: str
    value: object
    confidence: RuleConfidence
    v1_required: bool
    source_refs: tuple[str, ...]
    note: str | None


@dataclass(frozen=True)
class TrainingProfile:
    identifier: str
    name: str
    profile_version: str
    ruleset_version: str
    region: str
    reference_environment: str
    sources: dict[str, RuleSource]
    rules: dict[str, Rule]

    def inspection_summary(self) -> dict[str, object]:
        counts = Counter(rule.confidence.value for rule in self.rules.values())
        confidence_counts = {
            confidence.value: counts.get(confidence.value, 0) for confidence in RuleConfidence
        }
        return {
            "id": self.identifier,
            "name": self.name,
            "profile_version": self.profile_version,
            "ruleset_version": self.ruleset_version,
            "rule_count": len(self.rules),
            "confidence_counts": confidence_counts,
        }


def load_training_profile(path: Path | None = None) -> TrainingProfile:
    if path is None:
        resource = files("blackjack_trainer").joinpath(
            "data/profiles/lisbon_6_deck_csm.yaml"
        )
        with resource.open("r", encoding="utf-8") as stream:
            raw = yaml.safe_load(stream)
    else:
        with path.open("r", encoding="utf-8") as stream:
            raw = yaml.safe_load(stream)

    document = _mapping(raw, "profile document")
    profile_data = _mapping(document.get("profile"), "profile")
    ruleset_data = _mapping(document.get("ruleset"), "ruleset")
    sources_data = _mapping(ruleset_data.get("sources"), "ruleset.sources")
    rules_data = _mapping(ruleset_data.get("rules"), "ruleset.rules")

    sources = {
        identifier: _parse_source(identifier, source_data)
        for identifier, source_data in sources_data.items()
    }
    rules = {
        key: _parse_rule(key, rule_data, sources)
        for key, rule_data in rules_data.items()
    }

    return TrainingProfile(
        identifier=_text(profile_data, "id", "profile"),
        name=_text(profile_data, "name", "profile"),
        profile_version=_text(profile_data, "version", "profile"),
        ruleset_version=_text(ruleset_data, "version", "ruleset"),
        region=_text(profile_data, "region", "profile"),
        reference_environment=_text(profile_data, "reference_environment", "profile"),
        sources=sources,
        rules=rules,
    )


def inspect_default_training_profile() -> dict[str, object]:
    return load_training_profile().inspection_summary()


def _parse_source(identifier: str, raw: object) -> RuleSource:
    data = _mapping(raw, f"source {identifier}")
    return RuleSource(
        identifier=identifier,
        title=_text(data, "title", f"source {identifier}"),
        url=_text(data, "url", f"source {identifier}"),
    )


def _parse_rule(key: str, raw: object, sources: dict[str, RuleSource]) -> Rule:
    data = _mapping(raw, f"rule {key}")
    if "value" not in data:
        raise ProfileValidationError(f"rule {key} is missing value")

    confidence_text = _text(data, "confidence", f"rule {key}")
    try:
        confidence = RuleConfidence(confidence_text)
    except ValueError as error:
        raise ProfileValidationError(
            f"rule {key} has unknown confidence {confidence_text!r}"
        ) from error

    v1_required = data.get("v1_required")
    if not isinstance(v1_required, bool):
        raise ProfileValidationError(f"rule {key}.v1_required must be a boolean")
    if v1_required and confidence is RuleConfidence.UNRESOLVED:
        raise ProfileValidationError(f"V1-required rule {key} is unresolved")

    refs_raw = data.get("source_refs", [])
    if not isinstance(refs_raw, list) or not all(isinstance(ref, str) for ref in refs_raw):
        raise ProfileValidationError(f"rule {key}.source_refs must be a list of source ids")
    source_refs = tuple(cast(list[str], refs_raw))
    unknown_refs = sorted(set(source_refs) - sources.keys())
    if unknown_refs:
        raise ProfileValidationError(
            f"rule {key} references unknown sources: {', '.join(unknown_refs)}"
        )

    note_raw = data.get("note")
    if note_raw is not None and not isinstance(note_raw, str):
        raise ProfileValidationError(f"rule {key}.note must be text")

    if confidence is RuleConfidence.OFFICIAL_VERIFIED and not source_refs:
        raise ProfileValidationError(f"official rule {key} requires a source")
    provenance_note_required = confidence in {
        RuleConfidence.FIELD_OBSERVED,
        RuleConfidence.PRODUCT_DEFAULT,
    }
    if provenance_note_required and not note_raw:
        raise ProfileValidationError(f"rule {key} requires a provenance note")

    return Rule(
        key=key,
        value=data["value"],
        confidence=confidence,
        v1_required=v1_required,
        source_refs=source_refs,
        note=note_raw,
    )


def _mapping(raw: object, label: str) -> dict[str, Any]:
    if not isinstance(raw, dict) or not all(isinstance(key, str) for key in raw):
        raise ProfileValidationError(f"{label} must be a mapping")
    return cast(dict[str, Any], raw)


def _text(data: dict[str, Any], key: str, label: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ProfileValidationError(f"{label}.{key} must be non-empty text")
    return value
