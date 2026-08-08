from __future__ import annotations

from dataclasses import dataclass
from typing import cast

from blackjack_trainer.decision.actions import Action, LegalActions
from blackjack_trainer.decision.cards import Card, Rank
from blackjack_trainer.decision.hand import HandCompletion, HandEvaluation
from blackjack_trainer.decision.state import (
    DealerUpcard,
    HandCategory,
    NormalizedDecisionState,
)
from blackjack_trainer.profile import TrainingProfile


@dataclass(frozen=True)
class GameRules:
    allowed_deck_counts: tuple[int, ...]
    deck_count: int
    dealer_stands_on: int
    dealer_hits_soft_17: bool
    double_allowed_two_card_totals: tuple[int, ...]
    double_after_split: bool
    split_enabled: bool
    split_max_hands: int
    split_resplit: bool
    split_resplit_aces: bool
    split_aces_one_card: bool
    surrender_enabled: bool
    surrender_allowed_vs_dealer_ace: bool

    @classmethod
    def from_training_profile(cls, profile: TrainingProfile) -> GameRules:
        rules = cls(
            allowed_deck_counts=_expect_int_tuple(profile, "shoe.allowed_deck_counts"),
            deck_count=_expect_int(profile, "shoe.decks"),
            dealer_stands_on=_expect_int(profile, "dealer.stands_on"),
            dealer_hits_soft_17=_expect_bool(profile, "dealer.hits_soft_17"),
            double_allowed_two_card_totals=_expect_int_tuple(
                profile, "double.allowed_two_card_totals"
            ),
            double_after_split=_expect_bool(profile, "double.after_split"),
            split_enabled=_expect_bool(profile, "split.enabled"),
            split_max_hands=_expect_int(profile, "split.max_hands"),
            split_resplit=_expect_bool(profile, "split.resplit"),
            split_resplit_aces=_expect_bool(profile, "split.resplit_aces"),
            split_aces_one_card=_expect_bool(profile, "split.aces_one_card"),
            surrender_enabled=_expect_bool(profile, "surrender.enabled"),
            surrender_allowed_vs_dealer_ace=_expect_bool(
                profile, "surrender.allowed_vs_dealer_ace"
            ),
        )
        if rules.deck_count not in rules.allowed_deck_counts:
            raise ValueError("shoe.decks must be one of shoe.allowed_deck_counts")
        return rules

    def dealer_should_hit(self, *, total: int, is_soft: bool) -> bool:
        if total < self.dealer_stands_on:
            return True
        return total == 17 and is_soft and self.dealer_hits_soft_17

    def can_double(self, *, total: int, card_count: int, after_split: bool) -> bool:
        if card_count != 2:
            return False
        if after_split and not self.double_after_split:
            return False
        return total in self.double_allowed_two_card_totals

    def can_split(self, hand: HandEvaluation, *, current_hand_count: int) -> bool:
        if not self.split_enabled or not hand.is_pair:
            return False
        if current_hand_count >= self.split_max_hands:
            return False
        if hand.split_origin is None:
            return True
        if not self.split_resplit:
            return False
        return hand.split_origin is not Rank.ACE or self.split_resplit_aces

    def can_surrender(
        self,
        hand: HandEvaluation,
        *,
        dealer_upcard: Card,
        is_initial_decision: bool,
    ) -> bool:
        if not self.surrender_enabled or not is_initial_decision:
            return False
        if hand.card_count != 2 or hand.is_blackjack or hand.is_bust:
            return False
        return dealer_upcard.rank is not Rank.ACE or self.surrender_allowed_vs_dealer_ace

    def is_terminal(self, hand: HandEvaluation) -> bool:
        if hand.completion in {HandCompletion.DOUBLE, HandCompletion.SURRENDER}:
            return True
        if hand.is_blackjack or hand.is_bust or hand.total == 21:
            return True
        return (
            self.split_aces_one_card
            and hand.split_origin is Rank.ACE
            and hand.card_count >= 2
        )

    def legal_actions(
        self,
        hand: HandEvaluation,
        *,
        dealer_upcard: Card,
        current_hand_count: int,
        is_initial_decision: bool,
    ) -> LegalActions:
        if self.is_terminal(hand):
            return LegalActions(main=frozenset())

        actions = {Action.HIT, Action.STAND}
        if self.can_double(
            total=hand.total,
            card_count=hand.card_count,
            after_split=hand.split_origin is not None,
        ):
            actions.add(Action.DOUBLE)
        if self.can_split(hand, current_hand_count=current_hand_count):
            actions.add(Action.SPLIT)
        if self.can_surrender(
            hand,
            dealer_upcard=dealer_upcard,
            is_initial_decision=is_initial_decision,
        ):
            actions.add(Action.SURRENDER)
        return LegalActions(main=frozenset(actions))

    def normalize_main_decision(
        self,
        hand: HandEvaluation,
        *,
        dealer_upcard: Card,
    ) -> NormalizedDecisionState:
        if self.is_terminal(hand):
            raise ValueError("terminal hand has no main action decision")
        if hand.is_pair:
            if hand.pair_value is None:
                raise ValueError("pair hand is missing pair value")
            return NormalizedDecisionState(
                hand_category=HandCategory.PAIR,
                player_value=hand.pair_value,
                dealer_upcard=DealerUpcard.from_rank(dealer_upcard.rank),
            )
        return NormalizedDecisionState(
            hand_category=HandCategory.SOFT if hand.is_soft else HandCategory.HARD,
            player_value=hand.total,
            dealer_upcard=DealerUpcard.from_rank(dealer_upcard.rank),
        )


def _expect_int(profile: TrainingProfile, key: str) -> int:
    value = profile.rules[key].value
    if type(value) is not int:
        raise ValueError(f"{key} must be an integer")
    return value


def _expect_bool(profile: TrainingProfile, key: str) -> bool:
    value = profile.rules[key].value
    if type(value) is not bool:
        raise ValueError(f"{key} must be a boolean")
    return value


def _expect_int_tuple(profile: TrainingProfile, key: str) -> tuple[int, ...]:
    value = profile.rules[key].value
    if not isinstance(value, tuple) or not all(type(item) is int for item in value):
        raise ValueError(f"{key} must be a tuple of integers")
    return cast(tuple[int, ...], value)
