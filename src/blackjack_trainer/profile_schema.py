from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass

ValueValidator = Callable[[object], bool]


@dataclass(frozen=True)
class RuleSpec:
    v1_required: bool
    value_description: str
    validator: ValueValidator


def validate_rule_value(key: str, value: object) -> None:
    spec = RULE_SPECS[key]
    if not spec.validator(value):
        raise ValueError(f"{key}.value must be {spec.value_description}")


def _boolean(value: object) -> bool:
    return type(value) is bool


def _integer_between(minimum: int, maximum: int) -> ValueValidator:
    return lambda value: type(value) is int and minimum <= value <= maximum


def _integer_tuple(expected: tuple[int, ...]) -> ValueValidator:
    return lambda value: (
        type(value) is tuple
        and all(type(item) is int for item in value)
        and value == expected
    )


def _ratio(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[1-9]\d*:[1-9]\d*", value) is not None


def _fraction(value: object) -> bool:
    if not isinstance(value, str) or re.fullmatch(r"[1-9]\d*/[1-9]\d*", value) is None:
        return False
    numerator, denominator = (int(part) for part in value.split("/"))
    return numerator <= denominator


def _one_of(*allowed: object) -> ValueValidator:
    return lambda value: any(
        type(value) is type(candidate) and value == candidate for candidate in allowed
    )


def _nullable_boolean(value: object) -> bool:
    return value is None or _boolean(value)


def _spec(
    description: str,
    validator: ValueValidator,
    *,
    required: bool = True,
) -> RuleSpec:
    return RuleSpec(
        v1_required=required,
        value_description=description,
        validator=validator,
    )


_BOOL = _spec("a boolean", _boolean)
_OPTIONAL_BOOL = _spec("a boolean", _boolean, required=False)


RULE_SPECS: Mapping[str, RuleSpec] = {
    "shoe.allowed_deck_counts": _spec("[4, 6]", _integer_tuple((4, 6))),
    "shoe.decks": _spec("4 or 6", _one_of(4, 6)),
    "shoe.uses_csm": _BOOL,
    "shoe.burn_before_initial_deal": _BOOL,
    "shoe.shuffle_model": _spec(
        "round_reset_csm_approximation",
        _one_of("round_reset_csm_approximation"),
    ),
    "dealer.initial_upcard_count": _spec("1", _one_of(1)),
    "dealer.initial_hole_card_count": _spec("1", _one_of(1)),
    "dealer.reveals_hole_after_player_decisions": _BOOL,
    "dealer.peeks_before_player_decisions": _BOOL,
    "dealer.stands_on": _spec("an integer from 17 through 21", _integer_between(17, 21)),
    "dealer.hits_soft_17": _BOOL,
    "blackjack.payout": _spec("a positive ratio such as 3:2", _ratio),
    "blackjack.split_21_is_blackjack": _BOOL,
    "blackjack.beats_non_blackjack_21": _BOOL,
    "double.allowed_two_card_totals": _spec(
        "[9, 10, 11]",
        _integer_tuple((9, 10, 11)),
    ),
    "double.cards_after": _spec("1", _one_of(1)),
    "double.automatic_stand": _BOOL,
    "double.after_split": _BOOL,
    "split.enabled": _BOOL,
    "split.pair_same_value": _BOOL,
    "split.resplit": _BOOL,
    "split.aces_one_card": _BOOL,
    "split.max_hands": _spec("an integer from 2 through 24", _integer_between(2, 24)),
    "split.resplit_aces": _BOOL,
    "surrender.enabled": _BOOL,
    "surrender.allowed_vs_dealer_ace": _BOOL,
    "surrender.loss_fraction": _spec("a positive fraction no greater than 1", _fraction),
    "insurance.enabled": _BOOL,
    "insurance.max_original_stake_fraction": _spec(
        "a positive fraction no greater than 1",
        _fraction,
    ),
    "insurance.payout": _spec("a positive ratio such as 2:1", _ratio),
    "even_money.enabled": _BOOL,
    "special_rewards.suited_678_exists": _OPTIONAL_BOOL,
    "special_rewards.triple_7_exists": _OPTIONAL_BOOL,
    "special_rewards.required_total": _spec(
        "an integer from 1 through 21",
        _integer_between(1, 21),
        required=False,
    ),
    "special_rewards.award_multiplier": _spec(
        "an integer from 1 through 100",
        _integer_between(1, 100),
        required=False,
    ),
    "special_rewards.additive_to_main_settlement": _OPTIONAL_BOOL,
    "settlement.equal_totals_push": _OPTIONAL_BOOL,
    "trainer.strategy_scope": _spec(
        "total_dependent_standard",
        _one_of("total_dependent_standard"),
    ),
    "special_rewards.affect_v1_strategy": _BOOL,
    "profile.rules_editable": _BOOL,
    "special_rewards.applies_after_split": _spec(
        "a boolean or null while unresolved",
        _nullable_boolean,
        required=False,
    ),
}
