from random import Random

import pytest

from blackjack_trainer.decision import (
    Card,
    Hand,
    HandCategory,
    HandCompletion,
    HandOrigin,
    Rank,
    Suit,
)
from blackjack_trainer.question import RoundResetShoe


def test_six_deck_shoe_contains_six_of_every_physical_card() -> None:
    shoe = RoundResetShoe(deck_count=6, random_source=Random(7))

    assert shoe.full_card_count == 312
    assert {
        Card(rank=rank, suit=suit): shoe.copies_of(Card(rank=rank, suit=suit))
        for suit in Suit
        for rank in Rank
    } == {
        Card(rank=rank, suit=suit): 6
        for suit in Suit
        for rank in Rank
    }


def test_round_burns_one_card_draws_without_replacement_and_resets() -> None:
    shoe = RoundResetShoe(deck_count=6, random_source=Random(19))

    first_round = shoe.start_round()
    first_round_cards = tuple(first_round.deal_card() for _ in range(311))

    assert first_round.burn_card_count == 1
    assert first_round.remaining_card_count == 0
    assert all(first_round_cards.count(card) <= 6 for card in set(first_round_cards))

    first_round.complete()
    second_round = shoe.start_round()

    assert second_round.burn_card_count == 1
    assert second_round.remaining_card_count == 311


def test_multiple_aces_convert_between_soft_and_hard_totals() -> None:
    soft_hand = Hand(
        cards=(
            Card(Rank.ACE, Suit.SPADES),
            Card(Rank.ACE, Suit.HEARTS),
            Card(Rank.EIGHT, Suit.CLUBS),
        )
    )
    hard_hand = Hand(
        cards=soft_hand.cards + (Card(Rank.KING, Suit.DIAMONDS),)
    )

    assert (soft_hand.total, soft_hand.category) == (20, HandCategory.SOFT)
    assert (hard_hand.total, hard_hand.category) == (20, HandCategory.HARD)


def test_two_same_value_cards_are_a_pair() -> None:
    pair = Hand(
        cards=(
            Card(Rank.TEN, Suit.SPADES),
            Card(Rank.KING, Suit.HEARTS),
        )
    )

    assert pair.is_pair is True
    assert pair.category is HandCategory.PAIR


def test_split_origin_ace_and_ten_is_ordinary_terminal_twenty_one() -> None:
    cards = (
        Card(Rank.ACE, Suit.SPADES),
        Card(Rank.KING, Suit.HEARTS),
    )
    initial_hand = Hand(cards=cards)
    split_hand = Hand(cards=cards, origin=HandOrigin.SPLIT)

    assert initial_hand.is_natural_blackjack is True
    assert initial_hand.is_ordinary_twenty_one is False
    assert split_hand.is_natural_blackjack is False
    assert split_hand.is_ordinary_twenty_one is True
    assert initial_hand.is_terminal is True
    assert split_hand.is_terminal is True


def test_bust_and_completed_action_states_are_terminal() -> None:
    active_twenty = Hand(
        cards=(Card(Rank.KING, Suit.SPADES), Card(Rank.QUEEN, Suit.HEARTS))
    )
    bust = Hand(cards=active_twenty.cards + (Card(Rank.TWO, Suit.CLUBS),))
    doubled = Hand(
        cards=(Card(Rank.SIX, Suit.SPADES), Card(Rank.FIVE, Suit.HEARTS)),
        completion=HandCompletion.DOUBLED,
    )
    surrendered = Hand(
        cards=(Card(Rank.TEN, Suit.SPADES), Card(Rank.SIX, Suit.HEARTS)),
        completion=HandCompletion.SURRENDERED,
    )
    completed_split_aces = Hand(
        cards=(Card(Rank.ACE, Suit.SPADES), Card(Rank.NINE, Suit.HEARTS)),
        origin=HandOrigin.SPLIT,
        completion=HandCompletion.SPLIT_ACES,
    )

    assert active_twenty.is_terminal is False
    assert bust.is_bust is True and bust.is_terminal is True
    assert doubled.is_terminal is True
    assert surrendered.is_terminal is True
    assert completed_split_aces.is_terminal is True


def test_cli_demonstrates_a_complete_round_through_public_interfaces(
    capsys: pytest.CaptureFixture[str],
) -> None:
    from blackjack_trainer.cli import main

    exit_code = main(["round", "demo", "--seed", "23"])
    output = capsys.readouterr().out

    assert exit_code == 0
    assert all(
        fragment in output
        for fragment in (
            "Shoe cards: 312",
            "Burn card: hidden",
            "Cards available after burn: 311",
            "Player hand:",
            "Category:",
            "Pair:",
            "Natural Blackjack:",
            "Ordinary 21:",
            "Bust:",
            "Terminal Hand:",
            "Next round cards available after burn: 311",
        )
    )
