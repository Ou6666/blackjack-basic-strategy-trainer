import operator
from collections.abc import MutableMapping
from pathlib import Path
from typing import cast

import pytest

from blackjack_trainer.profile import (
    ProfileValidationError,
    load_training_profile,
)


def test_default_training_profile_has_stable_inspection_summary() -> None:
    inspection = load_training_profile().inspection_summary()

    assert inspection == {
        "id": "lisbon-6-deck-csm",
        "name": "Lisbon 6-Deck CSM",
        "profile_version": "0.1.0",
        "ruleset_version": "0.1.0",
        "strategy_dataset_id": "lisbon-6-deck-csm-standard",
        "strategy_dataset_version": "0.0.0",
        "strategy_dataset_status": "PENDING_REVIEW",
        "rule_count": 41,
        "confidence_counts": {
            "FIELD_OBSERVED": 3,
            "OFFICIAL_VERIFIED": 31,
            "PRODUCT_DEFAULT": 6,
            "UNRESOLVED": 1,
        },
    }


def test_cli_displays_profile_values_confidence_sources_and_versions(
    capsys: pytest.CaptureFixture[str],
) -> None:
    from blackjack_trainer.cli import main

    exit_code = main(["profile", "show"])
    output = capsys.readouterr().out

    expected_fragments = (
        "Lisbon 6-Deck CSM",
        "Profile version: 0.1.0",
        "Ruleset version: 0.1.0",
        "Strategy Dataset: lisbon-6-deck-csm-standard",
        "Strategy Dataset version: 0.0.0",
        "Strategy Dataset status: PENDING_REVIEW",
        "dealer.stands_on = 17 [OFFICIAL_VERIFIED]",
        "shoe.decks = 6 [FIELD_OBSERVED]",
        "special_rewards.applies_after_split = unresolved [UNRESOLVED]",
        "Portuguese regulated Blackjack/21 execution rules",
        "https://casino-lisboa.pt/pt/jogo/blackjack",
    )
    assert exit_code == 0 and all(fragment in output for fragment in expected_fragments)


def test_v1_required_rule_cannot_be_unresolved(tmp_path: Path) -> None:
    profile_path = tmp_path / "profile.yaml"
    profile_path.write_text(
        _profile_document(
            """
    dealer.stands_on:
      value: null
      confidence: UNRESOLVED
      v1_required: true
      note: This required rule has not been confirmed.
"""
        ),
        encoding="utf-8",
    )

    with pytest.raises(ProfileValidationError, match="V1-required rule dealer.stands_on"):
        load_training_profile(profile_path)


def test_rule_value_is_required(tmp_path: Path) -> None:
    profile_path = tmp_path / "profile.yaml"
    profile_path.write_text(
        _profile_document(
            """
    dealer.stands_on:
      confidence: PRODUCT_DEFAULT
      v1_required: true
      note: A test default.
"""
        ),
        encoding="utf-8",
    )

    with pytest.raises(ProfileValidationError, match="rule dealer.stands_on is missing value"):
        load_training_profile(profile_path)


def test_profile_rejects_missing_v1_required_rules(tmp_path: Path) -> None:
    profile_path = tmp_path / "profile.yaml"
    profile_path.write_text(
        _profile_document(
            """
    special_rewards.applies_after_split:
      value: null
      confidence: UNRESOLVED
      v1_required: false
      note: Deferred outside V1.
"""
        ),
        encoding="utf-8",
    )

    with pytest.raises(ProfileValidationError, match="missing V1-required rules"):
        load_training_profile(profile_path)


def test_profile_rejects_required_rule_marked_optional(tmp_path: Path) -> None:
    profile_path = tmp_path / "profile.yaml"
    profile_path.write_text(
        _profile_document(
            """
    shoe.decks:
      value: 6
      confidence: FIELD_OBSERVED
      v1_required: false
      note: Observed at the target table.
"""
        ),
        encoding="utf-8",
    )

    with pytest.raises(ProfileValidationError, match="shoe.decks.v1_required must be true"):
        load_training_profile(profile_path)


@pytest.mark.parametrize(
    ("rule", "value", "expected_error"),
    [
        ("shoe.decks", "six", "shoe.decks.value must be 4 or 6"),
        ("split.max_hands", "0", "split.max_hands.value must be an integer"),
        (
            "shoe.shuffle_model",
            "continuous_shuffle",
            "shoe.shuffle_model.value must be round_reset_csm_approximation",
        ),
        ("dealer.initial_upcard_count", "true", "dealer.initial_upcard_count.value must be 1"),
    ],
)
def test_profile_rejects_malformed_consumed_rule_value(
    tmp_path: Path,
    rule: str,
    value: str,
    expected_error: str,
) -> None:
    profile_path = tmp_path / "profile.yaml"
    profile_path.write_text(
        _profile_document(
            f"""
    {rule}:
      value: {value}
      confidence: FIELD_OBSERVED
      v1_required: true
      note: Observed at the target table.
"""
        ),
        encoding="utf-8",
    )

    with pytest.raises(ProfileValidationError, match=expected_error):
        load_training_profile(profile_path)


def test_loaded_profile_rules_cannot_be_mutated() -> None:
    profile = load_training_profile()
    existing_rule = profile.rules["shoe.decks"]

    with pytest.raises(TypeError):
        operator.setitem(
            cast(MutableMapping[str, object], profile.rules),
            "shoe.decks",
            existing_rule,
        )


def _profile_document(rules: str) -> str:
    return f"""
profile:
  id: test-profile
  name: Test Profile
  version: 0.0.0
  region: Test
  reference_environment: Test table
  strategy_dataset:
    id: test-strategy
    version: 0.0.0
    status: PENDING_REVIEW
ruleset:
  version: 0.0.0
  sources: {{}}
  rules:
{rules}
"""
