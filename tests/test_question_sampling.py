from pathlib import Path

import pytest

from blackjack_trainer.decision import (
    Action,
    DealerUpcard,
    HandCategory,
    LegalActions,
    NormalizedDecisionState,
    StrategyEngine,
    load_strategy_dataset,
)
from blackjack_trainer.question import (
    BalancedQuestionSampler,
    DecisionVariant,
    DecisionVariantKind,
    QuestionSamplingError,
)


def test_question_sampler_expands_conditional_cells_into_decision_variants(
    tmp_path: Path,
) -> None:
    dataset = _load_hard_strategy_dataset(
        tmp_path,
        rows=["16,Dh", "12,S"],
        action_codes=["S", "Dh"],
    )
    engine = StrategyEngine(dataset)

    sampler = BalancedQuestionSampler.from_dataset(dataset, seed=1)

    hard_16_vs_two = NormalizedDecisionState(
        hand_category=HandCategory.HARD,
        player_value=16,
        dealer_upcard=DealerUpcard.TWO,
    )
    preferred_variant = DecisionVariant(
        state=hard_16_vs_two,
        legal_actions=LegalActions(
            main=frozenset({Action.HIT, Action.STAND, Action.DOUBLE})
        ),
        kind=DecisionVariantKind.PREFERRED,
    )
    fallback_variant = DecisionVariant(
        state=hard_16_vs_two,
        legal_actions=LegalActions(main=frozenset({Action.HIT, Action.STAND})),
        kind=DecisionVariantKind.FALLBACK,
    )

    assert set(sampler.variants) == {
        preferred_variant,
        fallback_variant,
        DecisionVariant(
            state=NormalizedDecisionState(
                hand_category=HandCategory.HARD,
                player_value=12,
                dealer_upcard=DealerUpcard.TWO,
            ),
            legal_actions=LegalActions(main=frozenset({Action.HIT, Action.STAND})),
            kind=DecisionVariantKind.PREFERRED,
        ),
    }
    assert engine.lookup(
        hard_16_vs_two,
        legal_actions=preferred_variant.legal_actions,
    ).selected_action is Action.DOUBLE
    assert engine.lookup(
        hard_16_vs_two,
        legal_actions=fallback_variant.legal_actions,
    ).selected_action is Action.HIT


def test_balanced_sampler_visits_each_variant_once_before_repeating(
    tmp_path: Path,
) -> None:
    dataset = _load_hard_strategy_dataset(
        tmp_path,
        rows=["16,Dh", "12,S", "13,H"],
        action_codes=["H", "S", "Dh"],
    )
    sampler = BalancedQuestionSampler.from_dataset(dataset, seed=7)

    first_cycle = [sampler.next_variant() for _ in sampler.variants]

    assert set(first_cycle) == set(sampler.variants)
    assert len(first_cycle) == len(set(first_cycle))
    assert sampler.next_variant() in set(sampler.variants)


def test_balanced_sampler_seed_makes_sequence_reproducible(tmp_path: Path) -> None:
    dataset = _load_hard_strategy_dataset(
        tmp_path,
        rows=["16,Dh", "12,S", "13,H"],
        action_codes=["H", "S", "Dh"],
    )
    first = BalancedQuestionSampler.from_dataset(dataset, seed=21)
    second = BalancedQuestionSampler.from_dataset(dataset, seed=21)

    assert [first.next_variant() for _ in range(8)] == [
        second.next_variant() for _ in range(8)
    ]


def test_balanced_sampler_rejects_empty_variant_catalog() -> None:
    with pytest.raises(
        QuestionSamplingError,
        match="balanced sampling requires at least one decision variant",
    ):
        BalancedQuestionSampler.from_dataset(load_strategy_dataset(), seed=1)


def _load_hard_strategy_dataset(
    tmp_path: Path,
    *,
    rows: list[str],
    action_codes: list[str],
):
    manifest_path = tmp_path / "manifest.yaml"
    (tmp_path / "hard.csv").write_text(
        "player_value,2\n" + "\n".join(rows) + "\n",
        encoding="utf-8",
    )
    manifest_path.write_text(
        f"""
strategy_dataset:
  id: test
  version: 0.0.0
  status: PENDING_REVIEW
  ruleset_version: 0.1.0
  source_record: test
action_codes:
{_yaml_list(action_codes)}
matrices:
  hard:
    path: hard.csv
    required_columns: [player_value, "2"]
""",
        encoding="utf-8",
    )
    return load_strategy_dataset(manifest_path)


def _yaml_list(values: list[str]) -> str:
    return "\n".join(f"  - {value}" for value in values)
