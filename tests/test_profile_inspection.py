from pathlib import Path

import pytest

from blackjack_trainer.profile import (
    ProfileValidationError,
    inspect_default_training_profile,
    load_training_profile,
)


def test_default_training_profile_has_stable_inspection_summary() -> None:
    inspection = inspect_default_training_profile()

    assert inspection == {
        "id": "lisbon-6-deck-csm",
        "name": "Lisbon 6-Deck CSM",
        "profile_version": "0.1.0",
        "ruleset_version": "0.1.0",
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


def _profile_document(rules: str) -> str:
    return f"""
profile:
  id: test-profile
  name: Test Profile
  version: 0.0.0
  region: Test
  reference_environment: Test table
ruleset:
  version: 0.0.0
  sources: {{}}
  rules:
{rules}
"""
