from __future__ import annotations

from collections.abc import Sequence
from random import Random

from blackjack_trainer.decision.cards import Card, Rank, Suit


class Shoe:
    def __init__(self, cards: Sequence[Card]) -> None:
        self._cards = list(cards)

    @classmethod
    def standard(
        cls,
        *,
        deck_count: int,
        shuffle: bool = True,
        random_source: Random | None = None,
    ) -> Shoe:
        if deck_count < 1:
            raise ValueError("deck_count must be positive")

        cards = [
            Card(rank=rank, suit=suit, deck_index=deck_index)
            for deck_index in range(1, deck_count + 1)
            for suit in Suit
            for rank in Rank
        ]
        if shuffle:
            (random_source or Random()).shuffle(cards)
        return cls(cards)

    @property
    def remaining_cards(self) -> tuple[Card, ...]:
        return tuple(self._cards)

    @property
    def remaining_count(self) -> int:
        return len(self._cards)

    def draw(self) -> Card:
        if not self._cards:
            raise IndexError("cannot draw from an empty shoe")
        return self._cards.pop()

    def draw_many(self, count: int) -> tuple[Card, ...]:
        if count < 0:
            raise ValueError("count must be non-negative")
        return tuple(self.draw() for _ in range(count))
