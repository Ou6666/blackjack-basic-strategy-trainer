from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Suit(StrEnum):
    SPADES = "spades"
    HEARTS = "hearts"
    DIAMONDS = "diamonds"
    CLUBS = "clubs"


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

    @property
    def blackjack_value(self) -> int:
        if self is Rank.ACE:
            return 11
        if self in {Rank.TEN, Rank.JACK, Rank.QUEEN, Rank.KING}:
            return 10
        return int(self.value)

    @property
    def split_value(self) -> int:
        return self.blackjack_value


@dataclass(frozen=True)
class Card:
    rank: Rank
    suit: Suit
    deck_index: int

    def __post_init__(self) -> None:
        if self.deck_index < 1:
            raise ValueError("deck_index must be positive")
