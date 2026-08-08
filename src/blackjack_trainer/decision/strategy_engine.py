from __future__ import annotations

from dataclasses import dataclass

from blackjack_trainer.decision.actions import Action, LegalActions
from blackjack_trainer.decision.state import NormalizedDecisionState
from blackjack_trainer.decision.strategy_data import (
    StrategyActionCode,
    StrategyDataset,
    StrategyDatasetError,
)


@dataclass(frozen=True)
class StrategyDecision:
    state: NormalizedDecisionState
    action_code: StrategyActionCode
    selected_action: Action
    used_fallback: bool


class StrategyEngine:
    def __init__(self, dataset: StrategyDataset) -> None:
        self._cells = {cell.state: cell for cell in dataset.cells}

    def lookup(
        self,
        state: NormalizedDecisionState,
        *,
        legal_actions: LegalActions,
    ) -> StrategyDecision:
        cell = self._cells.get(state)
        if cell is None:
            raise StrategyDatasetError(f"strategy cell {_format_state(state)} is missing")

        preferred_action = cell.action_code.preferred_action
        if preferred_action in legal_actions.main:
            return StrategyDecision(
                state=state,
                action_code=cell.action_code,
                selected_action=preferred_action,
                used_fallback=False,
            )

        fallback_action = cell.action_code.fallback_action
        if fallback_action is None:
            raise StrategyDatasetError(
                f"strategy cell {_format_state(state)} prefers {preferred_action.value} "
                "but it is not legal and has no fallback"
            )
        if fallback_action not in legal_actions.main:
            raise StrategyDatasetError(
                f"strategy cell {_format_state(state)} fallback {fallback_action.value} "
                "is not legal"
            )
        return StrategyDecision(
            state=state,
            action_code=cell.action_code,
            selected_action=fallback_action,
            used_fallback=True,
        )


def _format_state(state: NormalizedDecisionState) -> str:
    return (
        f"{state.hand_category.value} {state.player_value} "
        f"vs {state.dealer_upcard.value}"
    )
