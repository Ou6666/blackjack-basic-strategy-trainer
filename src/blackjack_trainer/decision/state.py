from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from blackjack_trainer.decision.cards import Rank


class HandCategory(StrEnum):
    HARD = "hard"
    SOFT = "soft"
    PAIR = "pair"


class DealerUpcard(StrEnum):
    TWO = "2"
    THREE = "3"
    FOUR = "4"
    FIVE = "5"
    SIX = "6"
    SEVEN = "7"
    EIGHT = "8"
    NINE = "9"
    TEN = "10"
    ACE = "A"

    @classmethod
    def from_rank(cls, rank: Rank) -> DealerUpcard:
        match rank:
            case Rank.ACE:
                return cls.ACE
            case Rank.TWO:
                return cls.TWO
            case Rank.THREE:
                return cls.THREE
            case Rank.FOUR:
                return cls.FOUR
            case Rank.FIVE:
                return cls.FIVE
            case Rank.SIX:
                return cls.SIX
            case Rank.SEVEN:
                return cls.SEVEN
            case Rank.EIGHT:
                return cls.EIGHT
            case Rank.NINE:
                return cls.NINE
            case Rank.TEN | Rank.JACK | Rank.QUEEN | Rank.KING:
                return cls.TEN


@dataclass(frozen=True)
class NormalizedDecisionState:
    hand_category: HandCategory
    player_value: int
    dealer_upcard: DealerUpcard
