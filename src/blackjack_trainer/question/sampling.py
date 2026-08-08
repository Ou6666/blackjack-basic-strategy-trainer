from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum
from random import Random
from typing import Self

from blackjack_trainer.decision.actions import Action, LegalActions
from blackjack_trainer.decision.state import NormalizedDecisionState
from blackjack_trainer.decision.strategy_data import (
    StrategyActionCode,
    StrategyCell,
    StrategyDataset,
)


class QuestionSamplingError(ValueError):
    """Raised when a question sampler cannot produce valid practice prompts."""


class DecisionVariantKind(StrEnum):
    PREFERRED = "preferred"
    FALLBACK = "fallback"


@dataclass(frozen=True)
class DecisionVariant:
    state: NormalizedDecisionState
    legal_actions: LegalActions
    kind: DecisionVariantKind


class BalancedQuestionSampler:
    def __init__(
        self,
        variants: Iterable[DecisionVariant],
        *,
        seed: int | None = None,
    ) -> None:
        normalized_variants = tuple(variants)
        if not normalized_variants:
            raise QuestionSamplingError(
                "balanced sampling requires at least one decision variant"
            )
        self._variants = normalized_variants
        self._random = Random(seed)
        self._remaining_cycle: list[DecisionVariant] = []

    @classmethod
    def from_dataset(
        cls,
        dataset: StrategyDataset,
        *,
        seed: int | None = None,
    ) -> Self:
        return cls(_decision_variants_from_dataset(dataset), seed=seed)

    @property
    def variants(self) -> tuple[DecisionVariant, ...]:
        return self._variants

    def next_variant(self) -> DecisionVariant:
        if not self._remaining_cycle:
            self._remaining_cycle = list(self._variants)
            self._random.shuffle(self._remaining_cycle)
        return self._remaining_cycle.pop()


def _decision_variants_from_dataset(dataset: StrategyDataset) -> tuple[DecisionVariant, ...]:
    variants: list[DecisionVariant] = []
    for cell in dataset.cells:
        variants.extend(_decision_variants_for_cell(cell))
    return tuple(variants)


def _decision_variants_for_cell(cell: StrategyCell) -> tuple[DecisionVariant, ...]:
    action_code = cell.action_code
    preferred_variant = DecisionVariant(
        state=cell.state,
        legal_actions=_preferred_legal_actions(action_code.preferred_action),
        kind=DecisionVariantKind.PREFERRED,
    )
    if action_code.fallback_action is None:
        return (preferred_variant,)
    return (
        preferred_variant,
        DecisionVariant(
            state=cell.state,
            legal_actions=_fallback_legal_actions(action_code),
            kind=DecisionVariantKind.FALLBACK,
        ),
    )


def _preferred_legal_actions(preferred_action: Action) -> LegalActions:
    match preferred_action:
        case Action.HIT | Action.STAND:
            return LegalActions(main=_BASE_CONTINUING_ACTIONS)
        case Action.DOUBLE | Action.SPLIT | Action.SURRENDER:
            return LegalActions(
                main=_BASE_CONTINUING_ACTIONS.union({preferred_action})
            )


def _fallback_legal_actions(action_code: StrategyActionCode) -> LegalActions:
    fallback_action = action_code.fallback_action
    if fallback_action is None:
        raise QuestionSamplingError(
            f"strategy code {action_code.code} does not declare a fallback action"
        )

    return LegalActions(
        main=frozenset(
            action
            for action in _BASE_CONTINUING_ACTIONS.union({fallback_action})
            if action is not action_code.preferred_action
        )
    )


_BASE_CONTINUING_ACTIONS = frozenset({Action.HIT, Action.STAND})
