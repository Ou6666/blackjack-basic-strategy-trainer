import pytest

from blackjack_trainer.decision import Action, StrategyActionCode, StrategyDatasetError


@pytest.mark.parametrize(
    ("code", "preferred_action"),
    [
        ("H", Action.HIT),
        ("S", Action.STAND),
        ("D", Action.DOUBLE),
        ("P", Action.SPLIT),
        ("R", Action.SURRENDER),
    ],
)
def test_unconditional_strategy_action_codes_parse_to_single_actions(
    code: str,
    preferred_action: Action,
) -> None:
    parsed = StrategyActionCode.parse(code)

    assert parsed.code == code
    assert parsed.preferred_action is preferred_action
    assert parsed.fallback_action is None


@pytest.mark.parametrize(
    ("code", "preferred_action", "fallback_action"),
    [
        ("Dh", Action.DOUBLE, Action.HIT),
        ("Ds", Action.DOUBLE, Action.STAND),
        ("Rh", Action.SURRENDER, Action.HIT),
        ("Rs", Action.SURRENDER, Action.STAND),
    ],
)
def test_conditional_strategy_action_codes_parse_declared_fallbacks(
    code: str,
    preferred_action: Action,
    fallback_action: Action,
) -> None:
    parsed = StrategyActionCode.parse(code)

    assert parsed.code == code
    assert parsed.preferred_action is preferred_action
    assert parsed.fallback_action is fallback_action


@pytest.mark.parametrize("code", ["", "X", "HD", "DP", "dh", "Ph"])
def test_unknown_strategy_action_codes_are_rejected(code: str) -> None:
    with pytest.raises(StrategyDatasetError, match=f"unknown strategy action code {code!r}"):
        StrategyActionCode.parse(code)
