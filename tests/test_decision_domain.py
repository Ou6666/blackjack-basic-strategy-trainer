from collections import Counter

from blackjack_trainer.decision import (
    Action,
    Card,
    DealerUpcard,
    GameRules,
    Hand,
    HandCategory,
    HandCompletion,
    HandEvaluator,
    LegalActions,
    NormalizedDecisionState,
    Rank,
    RoundShoe,
    Shoe,
    Suit,
)
from blackjack_trainer.profile import load_training_profile


def test_action_codes_are_stable_blackjack_notation() -> None:
    assert Action.HIT.value == "H"
    assert Action.STAND.value == "S"
    assert Action.DOUBLE.value == "D"
    assert Action.SPLIT.value == "P"
    assert Action.SURRENDER.value == "R"


def test_standard_six_deck_shoe_contains_expected_physical_cards() -> None:
    shoe = Shoe.standard(deck_count=6, shuffle=False)

    rank_suit_counts = Counter((card.rank, card.suit) for card in shoe.remaining_cards)

    assert shoe.remaining_count == 312
    assert len(rank_suit_counts) == 52
    assert set(rank_suit_counts.values()) == {6}


def test_drawing_from_shoe_removes_one_physical_card() -> None:
    shoe = Shoe.standard(deck_count=6, shuffle=False)
    before = Counter(shoe.remaining_cards)

    drawn = shoe.draw()
    after = Counter(shoe.remaining_cards)

    assert shoe.remaining_count == 311
    assert after[drawn] == before[drawn] - 1


def test_round_shoe_burns_one_card_before_initial_deal() -> None:
    round_shoe = RoundShoe.standard(deck_count=6, shuffle=False)

    deal = round_shoe.begin_round()
    round_cards = {
        deal.burn_card,
        *deal.player_cards,
        deal.dealer_upcard,
        deal.dealer_hole_card,
    }

    assert len(round_cards) == 5
    assert round_shoe.remaining_count == 307
    assert round_cards.isdisjoint(round_shoe.remaining_cards)


def test_round_shoe_reset_returns_burned_and_dealt_cards_before_next_round() -> None:
    round_shoe = RoundShoe.standard(deck_count=6, shuffle=False)
    deal = round_shoe.begin_round()
    first_round_cards = {
        deal.burn_card,
        *deal.player_cards,
        deal.dealer_upcard,
        deal.dealer_hole_card,
    }

    round_shoe.reset_round()

    assert round_shoe.remaining_count == 312
    assert first_round_cards.issubset(round_shoe.remaining_cards)


def test_round_shoe_draws_additional_round_cards_without_replacement() -> None:
    round_shoe = RoundShoe.standard(deck_count=6, shuffle=False)
    round_shoe.begin_round()

    hit_card = round_shoe.draw_round_card()

    assert round_shoe.remaining_count == 306
    assert hit_card not in round_shoe.remaining_cards

    round_shoe.reset_round()

    assert hit_card in round_shoe.remaining_cards


def test_round_shoe_rejects_overlapping_active_rounds() -> None:
    round_shoe = RoundShoe.standard(deck_count=6, shuffle=False)
    round_shoe.begin_round()

    try:
        round_shoe.begin_round()
    except RuntimeError as error:
        assert str(error) == "round already in progress"
    else:
        raise AssertionError("expected an active round to block another initial deal")


def test_hand_evaluator_handles_multiple_aces_without_busting() -> None:
    hand = Hand(
        (
            _card(Rank.ACE, Suit.SPADES),
            _card(Rank.ACE, Suit.HEARTS),
            _card(Rank.NINE, Suit.CLUBS),
            _card(Rank.KING, Suit.DIAMONDS),
        )
    )

    evaluation = HandEvaluator().evaluate(hand)

    assert evaluation.total == 21
    assert not evaluation.is_soft
    assert not evaluation.is_bust


def test_hand_evaluator_distinguishes_soft_and_hard_totals() -> None:
    evaluator = HandEvaluator()

    soft_17 = evaluator.evaluate(
        Hand((_card(Rank.ACE, Suit.SPADES), _card(Rank.SIX, Suit.HEARTS)))
    )
    hard_17 = evaluator.evaluate(
        Hand(
            (
                _card(Rank.ACE, Suit.SPADES),
                _card(Rank.SIX, Suit.HEARTS),
                _card(Rank.TEN, Suit.CLUBS),
            )
        )
    )

    assert soft_17.total == 17
    assert soft_17.is_soft
    assert hard_17.total == 17
    assert not hard_17.is_soft


def test_hand_evaluator_distinguishes_natural_blackjack_from_normal_21() -> None:
    evaluator = HandEvaluator()

    natural = evaluator.evaluate(
        Hand((_card(Rank.TEN, Suit.SPADES), _card(Rank.ACE, Suit.HEARTS)))
    )
    split_ace_21 = evaluator.evaluate(
        Hand(
            (_card(Rank.ACE, Suit.SPADES), _card(Rank.KING, Suit.HEARTS)),
            split_origin=Rank.ACE,
        )
    )
    three_card_21 = evaluator.evaluate(
        Hand(
            (
                _card(Rank.SEVEN, Suit.SPADES),
                _card(Rank.FOUR, Suit.HEARTS),
                _card(Rank.QUEEN, Suit.CLUBS),
            )
        )
    )

    assert natural.is_blackjack
    assert split_ace_21.total == 21
    assert not split_ace_21.is_blackjack
    assert three_card_21.total == 21
    assert not three_card_21.is_blackjack


def test_hand_evaluator_recognizes_same_value_pairs() -> None:
    evaluator = HandEvaluator()

    eights = evaluator.evaluate(
        Hand((_card(Rank.EIGHT, Suit.SPADES), _card(Rank.EIGHT, Suit.HEARTS)))
    )
    ten_values = evaluator.evaluate(
        Hand((_card(Rank.QUEEN, Suit.SPADES), _card(Rank.KING, Suit.HEARTS)))
    )

    assert eights.is_pair
    assert ten_values.is_pair
    assert ten_values.pair_value == 10


def test_game_rules_allow_splitting_same_value_pairs_within_hand_limit() -> None:
    rules = GameRules.from_training_profile(load_training_profile())
    evaluator = HandEvaluator()
    pair = evaluator.evaluate(
        Hand((_card(Rank.QUEEN, Suit.SPADES), _card(Rank.KING, Suit.HEARTS)))
    )
    non_pair = evaluator.evaluate(
        Hand((_card(Rank.NINE, Suit.SPADES), _card(Rank.KING, Suit.HEARTS)))
    )

    assert rules.can_split(pair, current_hand_count=1)
    assert rules.can_split(pair, current_hand_count=3)
    assert not rules.can_split(pair, current_hand_count=4)
    assert not rules.can_split(non_pair, current_hand_count=1)


def test_game_rules_allow_resplitting_aces_within_profile_limit() -> None:
    rules = GameRules.from_training_profile(load_training_profile())
    pair_of_aces_after_split = HandEvaluator().evaluate(
        Hand(
            (_card(Rank.ACE, Suit.SPADES), _card(Rank.ACE, Suit.HEARTS)),
            split_origin=Rank.ACE,
        )
    )

    assert rules.can_split(pair_of_aces_after_split, current_hand_count=2)


def test_game_rules_restrict_surrender_to_initial_non_ace_decision() -> None:
    rules = GameRules.from_training_profile(load_training_profile())
    hand = HandEvaluator().evaluate(
        Hand((_card(Rank.TEN, Suit.SPADES), _card(Rank.SIX, Suit.HEARTS)))
    )

    assert rules.can_surrender(
        hand,
        dealer_upcard=_card(Rank.TEN, Suit.CLUBS),
        is_initial_decision=True,
    )
    assert not rules.can_surrender(
        hand,
        dealer_upcard=_card(Rank.ACE, Suit.CLUBS),
        is_initial_decision=True,
    )
    assert not rules.can_surrender(
        hand,
        dealer_upcard=_card(Rank.TEN, Suit.CLUBS),
        is_initial_decision=False,
    )


def test_game_rules_use_stand_on_all_17s_dealer_behavior() -> None:
    rules = GameRules.from_training_profile(load_training_profile())

    assert rules.dealer_should_hit(total=16, is_soft=False)
    assert not rules.dealer_should_hit(total=17, is_soft=False)
    assert not rules.dealer_should_hit(total=17, is_soft=True)
    assert not rules.dealer_should_hit(total=18, is_soft=True)


def test_completing_double_adds_one_card_doubles_bet_and_makes_hand_terminal() -> None:
    rules = GameRules.from_training_profile(load_training_profile())
    initial_hand = Hand((_card(Rank.SIX, Suit.SPADES), _card(Rank.FOUR, Suit.HEARTS)))

    doubled = initial_hand.complete_double(_card(Rank.FIVE, Suit.CLUBS))
    evaluation = HandEvaluator().evaluate(doubled)

    assert doubled.cards == (
        _card(Rank.SIX, Suit.SPADES),
        _card(Rank.FOUR, Suit.HEARTS),
        _card(Rank.FIVE, Suit.CLUBS),
    )
    assert doubled.bet_multiplier == 2
    assert doubled.completion is HandCompletion.DOUBLE
    assert rules.is_terminal(evaluation)


def test_split_ace_with_one_additional_card_is_terminal_but_not_blackjack() -> None:
    rules = GameRules.from_training_profile(load_training_profile())
    hand = Hand(
        (_card(Rank.ACE, Suit.SPADES), _card(Rank.KING, Suit.HEARTS)),
        split_origin=Rank.ACE,
    )

    evaluation = HandEvaluator().evaluate(hand)

    assert evaluation.total == 21
    assert not evaluation.is_blackjack
    assert rules.is_terminal(evaluation)


def test_completing_surrender_preserves_cards_and_makes_hand_terminal() -> None:
    rules = GameRules.from_training_profile(load_training_profile())
    initial_hand = Hand((_card(Rank.TEN, Suit.SPADES), _card(Rank.SIX, Suit.HEARTS)))

    surrendered = initial_hand.complete_surrender()
    evaluation = HandEvaluator().evaluate(surrendered)

    assert surrendered.cards == initial_hand.cards
    assert surrendered.bet_multiplier == 1
    assert surrendered.completion is HandCompletion.SURRENDER
    assert rules.is_terminal(evaluation)


def test_game_rules_are_derived_from_locked_training_profile() -> None:
    rules = GameRules.from_training_profile(load_training_profile())

    assert rules.deck_count == 6
    assert rules.allowed_deck_counts == (4, 6)
    assert rules.dealer_should_hit(total=16, is_soft=False)
    assert not rules.dealer_should_hit(total=17, is_soft=True)
    assert rules.can_double(total=10, card_count=2, after_split=True)
    assert not rules.can_double(total=10, card_count=3, after_split=False)


def test_legal_actions_include_double_and_surrender_for_initial_ten_total() -> None:
    rules = GameRules.from_training_profile(load_training_profile())
    hand = HandEvaluator().evaluate(
        Hand((_card(Rank.SIX, Suit.SPADES), _card(Rank.FOUR, Suit.HEARTS)))
    )

    legal_actions = rules.legal_actions(
        hand,
        dealer_upcard=_card(Rank.TEN, Suit.CLUBS),
        current_hand_count=1,
        is_initial_decision=True,
    )

    assert legal_actions == LegalActions(
        main=frozenset(
            {
                Action.HIT,
                Action.STAND,
                Action.DOUBLE,
                Action.SURRENDER,
            }
        )
    )


def test_legal_actions_include_split_for_initial_pair_with_capacity() -> None:
    rules = GameRules.from_training_profile(load_training_profile())
    hand = HandEvaluator().evaluate(
        Hand((_card(Rank.EIGHT, Suit.SPADES), _card(Rank.EIGHT, Suit.HEARTS)))
    )

    legal_actions = rules.legal_actions(
        hand,
        dealer_upcard=_card(Rank.TEN, Suit.CLUBS),
        current_hand_count=1,
        is_initial_decision=True,
    )

    assert Action.SPLIT in legal_actions.main
    assert Action.DOUBLE not in legal_actions.main


def test_legal_actions_for_later_non_terminal_hands_are_hit_or_stand_only() -> None:
    rules = GameRules.from_training_profile(load_training_profile())
    hand = HandEvaluator().evaluate(
        Hand(
            (
                _card(Rank.SIX, Suit.SPADES),
                _card(Rank.FOUR, Suit.HEARTS),
                _card(Rank.TWO, Suit.CLUBS),
            )
        )
    )

    legal_actions = rules.legal_actions(
        hand,
        dealer_upcard=_card(Rank.TEN, Suit.DIAMONDS),
        current_hand_count=1,
        is_initial_decision=False,
    )

    assert legal_actions == LegalActions(main=frozenset({Action.HIT, Action.STAND}))


def test_legal_actions_are_empty_for_terminal_hands() -> None:
    rules = GameRules.from_training_profile(load_training_profile())
    natural = HandEvaluator().evaluate(
        Hand((_card(Rank.ACE, Suit.SPADES), _card(Rank.KING, Suit.HEARTS)))
    )
    doubled = HandEvaluator().evaluate(
        Hand((_card(Rank.SIX, Suit.SPADES), _card(Rank.FOUR, Suit.HEARTS)))
        .complete_double(_card(Rank.FIVE, Suit.CLUBS))
    )

    assert (
        rules.legal_actions(
            natural,
            dealer_upcard=_card(Rank.TEN, Suit.CLUBS),
            current_hand_count=1,
            is_initial_decision=True,
        ).main
        == frozenset()
    )
    assert (
        rules.legal_actions(
            doubled,
            dealer_upcard=_card(Rank.TEN, Suit.CLUBS),
            current_hand_count=1,
            is_initial_decision=False,
        ).main
        == frozenset()
    )


def test_normalized_main_decision_collapses_ten_value_dealer_upcards() -> None:
    rules = GameRules.from_training_profile(load_training_profile())
    hand = HandEvaluator().evaluate(
        Hand((_card(Rank.TEN, Suit.SPADES), _card(Rank.SIX, Suit.HEARTS)))
    )

    state = rules.normalize_main_decision(
        hand,
        dealer_upcard=_card(Rank.QUEEN, Suit.CLUBS),
    )

    assert state == NormalizedDecisionState(
        hand_category=HandCategory.HARD,
        player_value=16,
        dealer_upcard=DealerUpcard.TEN,
    )


def test_normalized_main_decision_preserves_soft_totals_and_dealer_ace() -> None:
    rules = GameRules.from_training_profile(load_training_profile())
    hand = HandEvaluator().evaluate(
        Hand((_card(Rank.ACE, Suit.SPADES), _card(Rank.SIX, Suit.HEARTS)))
    )

    state = rules.normalize_main_decision(
        hand,
        dealer_upcard=_card(Rank.ACE, Suit.CLUBS),
    )

    assert state == NormalizedDecisionState(
        hand_category=HandCategory.SOFT,
        player_value=17,
        dealer_upcard=DealerUpcard.ACE,
    )


def test_normalized_main_decision_prioritizes_pairs_over_totals() -> None:
    rules = GameRules.from_training_profile(load_training_profile())
    hand = HandEvaluator().evaluate(
        Hand((_card(Rank.QUEEN, Suit.SPADES), _card(Rank.KING, Suit.HEARTS)))
    )

    state = rules.normalize_main_decision(
        hand,
        dealer_upcard=_card(Rank.FIVE, Suit.CLUBS),
    )

    assert state == NormalizedDecisionState(
        hand_category=HandCategory.PAIR,
        player_value=10,
        dealer_upcard=DealerUpcard.FIVE,
    )


def test_terminal_hand_has_no_normalized_main_decision() -> None:
    rules = GameRules.from_training_profile(load_training_profile())
    natural = HandEvaluator().evaluate(
        Hand((_card(Rank.ACE, Suit.SPADES), _card(Rank.KING, Suit.HEARTS)))
    )

    try:
        rules.normalize_main_decision(
            natural,
            dealer_upcard=_card(Rank.FIVE, Suit.CLUBS),
        )
    except ValueError as error:
        assert str(error) == "terminal hand has no main action decision"
    else:
        raise AssertionError("expected terminal hands to be excluded from main decisions")


def _card(rank: Rank, suit: Suit) -> Card:
    return Card(rank=rank, suit=suit, deck_index=1)
