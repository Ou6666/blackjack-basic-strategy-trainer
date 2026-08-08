from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from blackjack_trainer.decision.cards import Card, Rank


class HandCompletion(StrEnum):
    DOUBLE = "double"
    SURRENDER = "surrender"
    STAND = "stand"


@dataclass(frozen=True)
class Hand:
    cards: tuple[Card, ...]
    split_origin: Rank | None = None
    bet_multiplier: int = 1
    completion: HandCompletion | None = None

    @property
    def card_count(self) -> int:
        return len(self.cards)

    def add_card(self, card: Card) -> Hand:
        if self.completion is not None:
            raise ValueError("cannot add a card to a completed hand")
        return Hand(
            (*self.cards, card),
            split_origin=self.split_origin,
            bet_multiplier=self.bet_multiplier,
        )

    def complete_double(self, card: Card) -> Hand:
        if self.completion is not None:
            raise ValueError("cannot double a completed hand")
        return Hand(
            (*self.cards, card),
            split_origin=self.split_origin,
            bet_multiplier=self.bet_multiplier * 2,
            completion=HandCompletion.DOUBLE,
        )

    def complete_surrender(self) -> Hand:
        if self.completion is not None:
            raise ValueError("cannot surrender a completed hand")
        return Hand(
            self.cards,
            split_origin=self.split_origin,
            bet_multiplier=self.bet_multiplier,
            completion=HandCompletion.SURRENDER,
        )


@dataclass(frozen=True)
class HandEvaluation:
    total: int
    is_soft: bool
    is_bust: bool
    is_blackjack: bool
    is_pair: bool
    pair_value: int | None
    card_count: int
    split_origin: Rank | None
    completion: HandCompletion | None


class HandEvaluator:
    def evaluate(self, hand: Hand) -> HandEvaluation:
        if not hand.cards:
            raise ValueError("cannot evaluate an empty hand")

        total = sum(card.rank.blackjack_value for card in hand.cards)
        aces_counted_as_eleven = sum(1 for card in hand.cards if card.rank is Rank.ACE)
        while total > 21 and aces_counted_as_eleven:
            total -= 10
            aces_counted_as_eleven -= 1

        is_blackjack = hand.card_count == 2 and total == 21 and hand.split_origin is None
        is_pair = (
            hand.card_count == 2
            and hand.cards[0].rank.split_value == hand.cards[1].rank.split_value
        )
        pair_value = hand.cards[0].rank.split_value if is_pair else None

        return HandEvaluation(
            total=total,
            is_soft=aces_counted_as_eleven > 0,
            is_bust=total > 21,
            is_blackjack=is_blackjack,
            is_pair=is_pair,
            pair_value=pair_value,
            card_count=hand.card_count,
            split_origin=hand.split_origin,
            completion=hand.completion,
        )
