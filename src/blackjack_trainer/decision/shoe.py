from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from random import Random

from blackjack_trainer.decision.cards import Card, Rank, Suit


@dataclass(frozen=True)
class InitialDeal:
    burn_card: Card
    player_cards: tuple[Card, Card]
    dealer_upcard: Card
    dealer_hole_card: Card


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


class RoundShoe:
    def __init__(
        self,
        *,
        deck_count: int,
        shuffle: bool = True,
        random_source: Random | None = None,
    ) -> None:
        self._deck_count = deck_count
        self._shuffle = shuffle
        self._random_source = random_source
        self._shoe = Shoe.standard(
            deck_count=deck_count,
            shuffle=shuffle,
            random_source=random_source,
        )
        self._round_cards: tuple[Card, ...] = ()

    @classmethod
    def standard(
        cls,
        *,
        deck_count: int,
        shuffle: bool = True,
        random_source: Random | None = None,
    ) -> RoundShoe:
        return cls(deck_count=deck_count, shuffle=shuffle, random_source=random_source)

    @property
    def remaining_cards(self) -> tuple[Card, ...]:
        return self._shoe.remaining_cards

    @property
    def remaining_count(self) -> int:
        return self._shoe.remaining_count

    def begin_round(self) -> InitialDeal:
        if self._round_cards:
            raise RuntimeError("round already in progress")

        burn_card = self._shoe.draw()
        first_player_card = self._shoe.draw()
        dealer_upcard = self._shoe.draw()
        second_player_card = self._shoe.draw()
        dealer_hole_card = self._shoe.draw()

        deal = InitialDeal(
            burn_card=burn_card,
            player_cards=(first_player_card, second_player_card),
            dealer_upcard=dealer_upcard,
            dealer_hole_card=dealer_hole_card,
        )
        self._round_cards = (
            burn_card,
            *deal.player_cards,
            dealer_upcard,
            dealer_hole_card,
        )
        return deal

    def draw_round_card(self) -> Card:
        if not self._round_cards:
            raise RuntimeError("no round in progress")
        card = self._shoe.draw()
        self._round_cards = (*self._round_cards, card)
        return card

    def reset_round(self) -> None:
        self._shoe = Shoe.standard(
            deck_count=self._deck_count,
            shuffle=self._shuffle,
            random_source=self._random_source,
        )
        self._round_cards = ()
