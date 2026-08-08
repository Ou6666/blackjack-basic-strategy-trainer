from __future__ import annotations

from dataclasses import dataclass

from blackjack_trainer.decision.actions import Action


class StrategyDatasetError(ValueError):
    """Raised when strategy data is malformed or incompatible."""


@dataclass(frozen=True)
class StrategyActionCode:
    code: str
    preferred_action: Action
    fallback_action: Action | None

    @classmethod
    def parse(cls, code: str) -> StrategyActionCode:
        try:
            return _ACTION_CODES[code]
        except KeyError as error:
            raise StrategyDatasetError(f"unknown strategy action code {code!r}") from error


_ACTION_CODES = {
    "H": StrategyActionCode("H", Action.HIT, None),
    "S": StrategyActionCode("S", Action.STAND, None),
    "D": StrategyActionCode("D", Action.DOUBLE, None),
    "P": StrategyActionCode("P", Action.SPLIT, None),
    "R": StrategyActionCode("R", Action.SURRENDER, None),
    "Dh": StrategyActionCode("Dh", Action.DOUBLE, Action.HIT),
    "Ds": StrategyActionCode("Ds", Action.DOUBLE, Action.STAND),
    "Rh": StrategyActionCode("Rh", Action.SURRENDER, Action.HIT),
    "Rs": StrategyActionCode("Rs", Action.SURRENDER, Action.STAND),
}
