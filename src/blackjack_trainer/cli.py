from __future__ import annotations

import argparse
from collections.abc import Sequence
from random import Random
from typing import cast

from blackjack_trainer.decision import Card, Hand
from blackjack_trainer.profile import TrainingProfile, load_training_profile
from blackjack_trainer.question import RoundResetShoe


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="blackjack-trainer")
    commands = parser.add_subparsers(dest="command", required=True)
    profile_parser = commands.add_parser("profile", help="Inspect a Training Profile")
    profile_commands = profile_parser.add_subparsers(dest="profile_command", required=True)
    profile_commands.add_parser("show", help="Show the locked V1 Training Profile")
    round_parser = commands.add_parser("round", help="Demonstrate physical-card behavior")
    round_commands = round_parser.add_subparsers(dest="round_command", required=True)
    round_demo_parser = round_commands.add_parser("demo", help="Deal and evaluate one hand")
    round_demo_parser.add_argument("--seed", type=int, default=1)

    arguments = parser.parse_args(argv)
    if arguments.command == "profile" and arguments.profile_command == "show":
        print(format_training_profile(load_training_profile()))
        return 0
    if arguments.command == "round" and arguments.round_command == "demo":
        profile = load_training_profile()
        deck_count = cast(int, profile.rules["shoe.decks"].value)
        print(format_round_demo(deck_count=deck_count, seed=arguments.seed))
        return 0
    parser.error("unknown command")


def format_training_profile(profile: TrainingProfile) -> str:
    lines = [
        profile.name,
        f"Profile id: {profile.identifier}",
        f"Profile version: {profile.profile_version}",
        f"Ruleset version: {profile.ruleset_version}",
        f"Strategy Dataset: {profile.strategy_dataset.identifier}",
        f"Strategy Dataset version: {profile.strategy_dataset.version}",
        f"Strategy Dataset status: {profile.strategy_dataset.status.value}",
        f"Region: {profile.region}",
        f"Reference environment: {profile.reference_environment}",
        "",
        "Rules:",
    ]

    for key, rule in sorted(profile.rules.items()):
        lines.append(f"- {key} = {_format_value(rule.value)} [{rule.confidence.value}]")
        if rule.source_refs:
            lines.append(f"  Sources: {', '.join(rule.source_refs)}")
        if rule.note:
            lines.append(f"  Note: {rule.note}")

    lines.extend(["", "Sources:"])
    for identifier, source in sorted(profile.sources.items()):
        lines.append(f"- {identifier}: {source.title}")
        lines.append(f"  {source.url}")
    return "\n".join(lines)


def format_round_demo(*, deck_count: int, seed: int) -> str:
    shoe = RoundResetShoe(deck_count=deck_count, random_source=Random(seed))
    round_ = shoe.start_round()
    available_after_burn = round_.remaining_card_count
    hand = Hand(cards=(round_.deal_card(), round_.deal_card()))
    round_.complete()
    next_round = shoe.start_round()
    next_round_available = next_round.remaining_card_count
    next_round.complete()

    return "\n".join(
        (
            f"Shoe cards: {shoe.full_card_count}",
            "Burn card: hidden",
            f"Cards available after burn: {available_after_burn}",
            f"Player hand: {', '.join(_format_card(card) for card in hand.cards)}",
            f"Total: {hand.total}",
            f"Category: {hand.category.value}",
            f"Pair: {_format_boolean(hand.is_pair)}",
            f"Natural Blackjack: {_format_boolean(hand.is_natural_blackjack)}",
            f"Ordinary 21: {_format_boolean(hand.is_ordinary_twenty_one)}",
            f"Bust: {_format_boolean(hand.is_bust)}",
            f"Terminal Hand: {_format_boolean(hand.is_terminal)}",
            f"Next round cards available after burn: {next_round_available}",
        )
    )


def _format_card(card: Card) -> str:
    return f"{card.rank.value} of {card.suit.value}"


def _format_boolean(value: bool) -> str:
    return str(value).lower()


def _format_value(value: object) -> str:
    if value is None:
        return "unresolved"
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, (list, tuple)):
        return f"[{', '.join(str(item) for item in value)}]"
    return str(value)
