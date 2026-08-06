from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from importlib.resources import files
from pathlib import Path
from types import MappingProxyType
from typing import Any, cast

import yaml

from blackjack_trainer.profile_schema import RULE_SPECS, validate_rule_value


class ProfileValidationError(ValueError):
    """Raised when a Training Profile cannot be used safely."""


class RuleConfidence(StrEnum):
    OFFICIAL_VERIFIED = "OFFICIAL_VERIFIED"
    FIELD_OBSERVED = "FIELD_OBSERVED"
    PRODUCT_DEFAULT = "PRODUCT_DEFAULT"
    UNRESOLVED = "UNRESOLVED"


class StrategyDatasetStatus(StrEnum):
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"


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
class StrategyDatasetBinding:
    identifier: str
    version: str
    status: StrategyDatasetStatus


@dataclass(frozen=True)
class TrainingProfile:
    identifier: str
    name: str
    profile_version: str
    ruleset_version: str
    region: str
    reference_environment: str
    strategy_dataset: StrategyDatasetBinding
    sources: Mapping[str, RuleSource]
    rules: Mapping[str, Rule]

    @property
    def shoe_deck_count(self) -> int:
        value = self.rules["shoe.decks"].value
        if type(value) is not int:
            raise ProfileValidationError("validated shoe.decks rule is not an integer")
        return value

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
            "strategy_dataset_id": self.strategy_dataset.identifier,
            "strategy_dataset_version": self.strategy_dataset.version,
            "strategy_dataset_status": self.strategy_dataset.status.value,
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
    strategy_data = _mapping(profile_data.get("strategy_dataset"), "profile.strategy_dataset")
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
    missing_required = sorted(
        key for key, spec in RULE_SPECS.items() if spec.v1_required and key not in rules
    )
    if missing_required:
        raise ProfileValidationError(
            f"profile is missing V1-required rules: {', '.join(missing_required)}"
        )

    status_text = _text(strategy_data, "status", "profile.strategy_dataset")
    try:
        strategy_status = StrategyDatasetStatus(status_text)
    except ValueError as error:
        raise ProfileValidationError(
            f"profile.strategy_dataset.status has unknown value {status_text!r}"
        ) from error

    return TrainingProfile(
        identifier=_text(profile_data, "id", "profile"),
        name=_text(profile_data, "name", "profile"),
        profile_version=_text(profile_data, "version", "profile"),
        ruleset_version=_text(ruleset_data, "version", "ruleset"),
        region=_text(profile_data, "region", "profile"),
        reference_environment=_text(profile_data, "reference_environment", "profile"),
        strategy_dataset=StrategyDatasetBinding(
            identifier=_text(strategy_data, "id", "profile.strategy_dataset"),
            version=_text(strategy_data, "version", "profile.strategy_dataset"),
            status=strategy_status,
        ),
        sources=MappingProxyType(sources),
        rules=MappingProxyType(rules),
    )


def _parse_source(identifier: str, raw: object) -> RuleSource:
    data = _mapping(raw, f"source {identifier}")
    return RuleSource(
        identifier=identifier,
        title=_text(data, "title", f"source {identifier}"),
        url=_text(data, "url", f"source {identifier}"),
    )


def _parse_rule(key: str, raw: object, sources: Mapping[str, RuleSource]) -> Rule:
    if key not in RULE_SPECS:
        raise ProfileValidationError(f"unknown rule {key}")
    spec = RULE_SPECS[key]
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
    if v1_required is not spec.v1_required:
        expected = str(spec.v1_required).lower()
        raise ProfileValidationError(f"{key}.v1_required must be {expected}")
    if v1_required and confidence is RuleConfidence.UNRESOLVED:
        raise ProfileValidationError(f"V1-required rule {key} is unresolved")

    value = _freeze_value(data["value"])
    if confidence is RuleConfidence.UNRESOLVED and value is not None:
        raise ProfileValidationError(f"unresolved rule {key} must have a null value")
    if confidence is not RuleConfidence.UNRESOLVED and value is None:
        raise ProfileValidationError(f"resolved rule {key} cannot have a null value")
    try:
        validate_rule_value(key, value)
    except ValueError as error:
        raise ProfileValidationError(str(error)) from error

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
        value=value,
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


def _freeze_value(value: object) -> object:
    if isinstance(value, list):
        return tuple(_freeze_value(item) for item in value)
    if isinstance(value, dict):
        frozen = {str(key): _freeze_value(item) for key, item in value.items()}
        return MappingProxyType(frozen)
    return value
