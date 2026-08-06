from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Rank(StrEnum):
    ACE = "A"
    TWO = "2"
    THREE = "3"
    FOUR = "4"
    FIVE = "5"
    SIX = "6"
    SEVEN = "7"
    EIGHT = "8"
    NINE = "9"
    TEN = "10"
    JACK = "J"
    QUEEN = "Q"
    KING = "K"


class Suit(StrEnum):
    CLUBS = "clubs"
    DIAMONDS = "diamonds"
    HEARTS = "hearts"
    SPADES = "spades"


@dataclass(frozen=True)
class Card:
    rank: Rank
    suit: Suit


class HandCategory(StrEnum):
    HARD = "HARD"
    SOFT = "SOFT"
    PAIR = "PAIR"


class HandOrigin(StrEnum):
    INITIAL = "INITIAL"
    SPLIT = "SPLIT"


class HandCompletion(StrEnum):
    ACTIVE = "ACTIVE"
    DOUBLED = "DOUBLED"
    SURRENDERED = "SURRENDERED"
    SPLIT_ACES = "SPLIT_ACES"


@dataclass(frozen=True)
class Hand:
    cards: tuple[Card, ...]
    origin: HandOrigin = HandOrigin.INITIAL
    completion: HandCompletion = HandCompletion.ACTIVE

    def __post_init__(self) -> None:
        if not self.cards:
            raise ValueError("a hand must contain at least one card")

    @property
    def total(self) -> int:
        return _total_and_softness(self.cards)[0]

    @property
    def is_pair(self) -> bool:
        return len(self.cards) == 2 and (
            _RANK_VALUES[self.cards[0].rank] == _RANK_VALUES[self.cards[1].rank]
        )

    @property
    def is_natural_blackjack(self) -> bool:
        return (
            self.origin is HandOrigin.INITIAL
            and len(self.cards) == 2
            and self.total == 21
            and any(card.rank is Rank.ACE for card in self.cards)
        )

    @property
    def is_ordinary_twenty_one(self) -> bool:
        return self.total == 21 and not self.is_natural_blackjack

    @property
    def is_bust(self) -> bool:
        return self.total > 21

    @property
    def is_terminal(self) -> bool:
        return self.total >= 21 or self.completion is not HandCompletion.ACTIVE

    @property
    def category(self) -> HandCategory:
        if self.is_pair:
            return HandCategory.PAIR
        return HandCategory.SOFT if _total_and_softness(self.cards)[1] else HandCategory.HARD


_RANK_VALUES = {
    Rank.ACE: 11,
    Rank.TWO: 2,
    Rank.THREE: 3,
    Rank.FOUR: 4,
    Rank.FIVE: 5,
    Rank.SIX: 6,
    Rank.SEVEN: 7,
    Rank.EIGHT: 8,
    Rank.NINE: 9,
    Rank.TEN: 10,
    Rank.JACK: 10,
    Rank.QUEEN: 10,
    Rank.KING: 10,
}


def _total_and_softness(cards: tuple[Card, ...]) -> tuple[int, bool]:
    total = sum(_RANK_VALUES[card.rank] for card in cards)
    soft_aces = sum(card.rank is Rank.ACE for card in cards)
    while total > 21 and soft_aces:
        total -= 10
        soft_aces -= 1
    return total, soft_aces > 0
