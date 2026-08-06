from __future__ import annotations

import argparse
from collections.abc import Sequence

from blackjack_trainer.profile import TrainingProfile, load_training_profile


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="blackjack-trainer")
    commands = parser.add_subparsers(dest="command", required=True)
    profile_parser = commands.add_parser("profile", help="Inspect a Training Profile")
    profile_commands = profile_parser.add_subparsers(dest="profile_command", required=True)
    profile_commands.add_parser("show", help="Show the locked V1 Training Profile")

    arguments = parser.parse_args(argv)
    if arguments.command == "profile" and arguments.profile_command == "show":
        print(format_training_profile(load_training_profile()))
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


def _format_value(value: object) -> str:
    if value is None:
        return "unresolved"
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, (list, tuple)):
        return f"[{', '.join(str(item) for item in value)}]"
    return str(value)
