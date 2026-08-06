from __future__ import annotations

from collections import Counter
from collections.abc import Callable
from random import Random

from blackjack_trainer.decision import Card, Rank, Suit


class RoundInProgressError(RuntimeError):
    """Raised when a second round is started before the first is complete."""


class RoundClosedError(RuntimeError):
    """Raised when a caller tries to deal from a completed round."""


class ShoeExhaustedError(RuntimeError):
    """Raised when no unburned card remains in the current round."""


class Round:
    def __init__(
        self,
        *,
        available_cards: list[Card],
        on_complete: Callable[[Round], None],
    ) -> None:
        self._available_cards = available_cards
        self._on_complete = on_complete
        self._is_complete = False

    @property
    def burn_card_count(self) -> int:
        return 1

    @property
    def remaining_card_count(self) -> int:
        return len(self._available_cards)

    def deal_card(self) -> Card:
        if self._is_complete:
            raise RoundClosedError("cannot deal from a completed round")
        if not self._available_cards:
            raise ShoeExhaustedError("no cards remain in this round")
        return self._available_cards.pop()

    def complete(self) -> None:
        if not self._is_complete:
            self._is_complete = True
            self._on_complete(self)


class RoundResetShoe:
    def __init__(self, *, deck_count: int, random_source: Random) -> None:
        if deck_count <= 0:
            raise ValueError("deck_count must be positive")
        self._random_source = random_source
        self._full_cards = tuple(
            Card(rank=rank, suit=suit)
            for _ in range(deck_count)
            for suit in Suit
            for rank in Rank
        )
        self._card_counts = Counter(self._full_cards)
        self._active_round: Round | None = None

    @property
    def full_card_count(self) -> int:
        return len(self._full_cards)

    def copies_of(self, card: Card) -> int:
        return self._card_counts[card]

    def start_round(self) -> Round:
        if self._active_round is not None:
            raise RoundInProgressError("complete the active round before starting another")

        available_cards = list(self._full_cards)
        self._random_source.shuffle(available_cards)
        available_cards.pop()
        round_ = Round(
            available_cards=available_cards,
            on_complete=self._complete_round,
        )
        self._active_round = round_
        return round_

    def _complete_round(self, round_: Round) -> None:
        if round_ is self._active_round:
            self._active_round = None
