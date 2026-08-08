from __future__ import annotations

import csv
from collections.abc import Mapping
from dataclasses import dataclass, field
from importlib.resources import files
from importlib.resources.abc import Traversable
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Any, cast

import yaml

from blackjack_trainer.decision.actions import Action
from blackjack_trainer.decision.state import (
    DealerUpcard,
    HandCategory,
    NormalizedDecisionState,
)
from blackjack_trainer.profile import TrainingProfile


class StrategyDatasetError(ValueError):
    """Raised when strategy data is malformed or incompatible."""


@dataclass(frozen=True)
class StrategyActionCode:
    code: str
    preferred_action: Action
    fallback_action: Action | None

    @classmethod
    def parse(cls, code: str) -> StrategyActionCode:
        try:
            return _ACTION_CODES[code]
        except KeyError as error:
            raise StrategyDatasetError(f"unknown strategy action code {code!r}") from error


_ACTION_CODES = {
    "H": StrategyActionCode("H", Action.HIT, None),
    "S": StrategyActionCode("S", Action.STAND, None),
    "D": StrategyActionCode("D", Action.DOUBLE, None),
    "P": StrategyActionCode("P", Action.SPLIT, None),
    "R": StrategyActionCode("R", Action.SURRENDER, None),
    "Dh": StrategyActionCode("Dh", Action.DOUBLE, Action.HIT),
    "Ds": StrategyActionCode("Ds", Action.DOUBLE, Action.STAND),
    "Rh": StrategyActionCode("Rh", Action.SURRENDER, Action.HIT),
    "Rs": StrategyActionCode("Rs", Action.SURRENDER, Action.STAND),
}


@dataclass(frozen=True)
class StrategyMatrixManifest:
    name: str
    path: str
    required_columns: tuple[str, ...]


@dataclass(frozen=True)
class StrategyDatasetManifest:
    identifier: str
    version: str
    status: str
    ruleset_version: str
    source_record: str
    action_codes: Mapping[str, StrategyActionCode]
    matrices: Mapping[str, StrategyMatrixManifest]
    _base_path: Path | Traversable = field(repr=False, compare=False)

    def assert_compatible_with(self, profile: TrainingProfile) -> None:
        if self.identifier != profile.strategy_dataset.identifier:
            raise StrategyDatasetError(
                f"strategy dataset id {self.identifier} does not match profile binding "
                f"{profile.strategy_dataset.identifier}"
            )
        if self.version != profile.strategy_dataset.version:
            raise StrategyDatasetError(
                f"strategy dataset version {self.version} does not match profile binding "
                f"{profile.strategy_dataset.version}"
            )
        if self.status != profile.strategy_dataset.status.value:
            raise StrategyDatasetError(
                f"strategy dataset status {self.status} does not match profile binding "
                f"{profile.strategy_dataset.status.value}"
            )
        if self.ruleset_version != profile.ruleset_version:
            raise StrategyDatasetError(
                f"strategy dataset ruleset version {self.ruleset_version} does not match "
                f"profile ruleset version {profile.ruleset_version}"
            )


def load_strategy_dataset_manifest(path: Path | None = None) -> StrategyDatasetManifest:
    if path is None:
        base_path = files("blackjack_trainer").joinpath(
            "data/strategy/lisbon_6_deck_csm_standard"
        )
        with base_path.joinpath("manifest.yaml").open("r", encoding="utf-8") as stream:
            raw = yaml.safe_load(stream)
    else:
        base_path = path.parent
        with path.open("r", encoding="utf-8") as stream:
            raw = yaml.safe_load(stream)

    document = _mapping(raw, "strategy dataset manifest")
    dataset = _mapping(document.get("strategy_dataset"), "strategy_dataset")
    action_codes = _parse_action_codes(document.get("action_codes"))
    matrices = {
        name: _parse_matrix_manifest(name, matrix_data, base_path)
        for name, matrix_data in _mapping(document.get("matrices"), "matrices").items()
    }
    return StrategyDatasetManifest(
        identifier=_text(dataset, "id", "strategy_dataset"),
        version=_text(dataset, "version", "strategy_dataset"),
        status=_text(dataset, "status", "strategy_dataset"),
        ruleset_version=_text(dataset, "ruleset_version", "strategy_dataset"),
        source_record=_text(dataset, "source_record", "strategy_dataset"),
        action_codes=MappingProxyType(action_codes),
        matrices=MappingProxyType(matrices),
        _base_path=base_path,
    )


@dataclass(frozen=True)
class StrategyCell:
    state: NormalizedDecisionState
    action_code: StrategyActionCode


@dataclass(frozen=True)
class StrategyDataset:
    manifest: StrategyDatasetManifest
    cells: tuple[StrategyCell, ...]


def load_strategy_dataset(path: Path | None = None) -> StrategyDataset:
    manifest = load_strategy_dataset_manifest(path)
    cells: list[StrategyCell] = []
    seen_states: set[NormalizedDecisionState] = set()
    for matrix_name, matrix in manifest.matrices.items():
        if matrix_name not in _MAIN_MATRIX_CATEGORIES:
            continue
        for cell in _load_main_matrix_cells(manifest, matrix_name, matrix):
            if cell.state in seen_states:
                raise StrategyDatasetError(
                    f"duplicate strategy cell {_format_state(cell.state)}"
                )
            seen_states.add(cell.state)
            cells.append(cell)
    return StrategyDataset(manifest=manifest, cells=tuple(cells))


def _parse_action_codes(raw: object) -> dict[str, StrategyActionCode]:
    if not isinstance(raw, list) or not all(isinstance(code, str) for code in raw):
        raise StrategyDatasetError("action_codes must be a list of text codes")
    parsed: dict[str, StrategyActionCode] = {}
    for code in cast(list[str], raw):
        if code in parsed:
            raise StrategyDatasetError(f"duplicate strategy action code {code!r}")
        parsed[code] = StrategyActionCode.parse(code)
    return parsed


def _parse_matrix_manifest(
    name: str,
    raw: object,
    base_path: Path | Traversable,
) -> StrategyMatrixManifest:
    data = _mapping(raw, f"matrix {name}")
    path = _text(data, "path", f"matrix {name}")
    path_parts = PurePosixPath(path).parts
    if (
        path.startswith("/")
        or "\\" in path
        or ".." in path_parts
        or not path.endswith(".csv")
    ):
        raise StrategyDatasetError(f"matrix {name}.path must be a relative CSV path")
    required_columns = _text_tuple(data, "required_columns", f"matrix {name}")
    actual_columns = _read_csv_header(base_path, path)
    if actual_columns != required_columns:
        raise StrategyDatasetError(
            f"matrix {name} CSV header does not match required_columns"
        )
    return StrategyMatrixManifest(
        name=name,
        path=path,
        required_columns=required_columns,
    )


def _read_csv_header(base_path: Path | Traversable, relative_path: str) -> tuple[str, ...]:
    path_parts = relative_path.split("/")
    try:
        if isinstance(base_path, Path):
            local_matrix_path = base_path.joinpath(*path_parts)
            with local_matrix_path.open("r", encoding="utf-8", newline="") as stream:
                reader = csv.reader(stream)
                header = next(reader)
        else:
            resource_matrix_path = base_path.joinpath(*path_parts)
            with resource_matrix_path.open("r", encoding="utf-8") as stream:
                reader = csv.reader(stream)
                header = next(reader)
    except FileNotFoundError as error:
        raise StrategyDatasetError(f"matrix CSV file {relative_path} does not exist") from error
    except StopIteration as error:
        raise StrategyDatasetError(f"matrix CSV file {relative_path} is empty") from error
    return tuple(header)


def _load_main_matrix_cells(
    manifest: StrategyDatasetManifest,
    matrix_name: str,
    matrix: StrategyMatrixManifest,
) -> tuple[StrategyCell, ...]:
    hand_category = _MAIN_MATRIX_CATEGORIES[matrix_name]
    cells = []
    for row in _read_csv_rows(manifest._base_path, matrix.path):
        player_value = _parse_player_value(row.get("player_value"), matrix_name)
        for column in matrix.required_columns[1:]:
            code = row.get(column, "").strip()
            if not code:
                continue
            action_code = StrategyActionCode.parse(code)
            if action_code.code not in manifest.action_codes:
                raise StrategyDatasetError(
                    f"strategy action code {action_code.code!r} is not declared in manifest"
                )
            cells.append(
                StrategyCell(
                    state=NormalizedDecisionState(
                        hand_category=hand_category,
                        player_value=player_value,
                        dealer_upcard=_dealer_upcard_from_column(column),
                    ),
                    action_code=action_code,
                )
            )
    return tuple(cells)


def _read_csv_rows(
    base_path: Path | Traversable,
    relative_path: str,
) -> tuple[dict[str, str], ...]:
    path_parts = relative_path.split("/")
    if isinstance(base_path, Path):
        local_matrix_path = base_path.joinpath(*path_parts)
        with local_matrix_path.open("r", encoding="utf-8", newline="") as stream:
            return tuple(csv.DictReader(stream))
    resource_matrix_path = base_path.joinpath(*path_parts)
    with resource_matrix_path.open("r", encoding="utf-8") as stream:
        return tuple(csv.DictReader(stream))


def _parse_player_value(raw: str | None, matrix_name: str) -> int:
    if raw is None or not raw.strip():
        raise StrategyDatasetError(f"matrix {matrix_name} row is missing player_value")
    try:
        return int(raw)
    except ValueError as error:
        raise StrategyDatasetError(
            f"matrix {matrix_name} player_value {raw!r} must be an integer"
        ) from error


def _dealer_upcard_from_column(column: str) -> DealerUpcard:
    try:
        return _DEALER_UPCARD_COLUMNS[column]
    except KeyError as error:
        raise StrategyDatasetError(f"unknown dealer upcard column {column!r}") from error


def _format_state(state: NormalizedDecisionState) -> str:
    return (
        f"{state.hand_category.value} {state.player_value} "
        f"vs {state.dealer_upcard.value}"
    )


_MAIN_MATRIX_CATEGORIES = {
    "hard": HandCategory.HARD,
    "soft": HandCategory.SOFT,
    "pair": HandCategory.PAIR,
}

_DEALER_UPCARD_COLUMNS = {
    "2": DealerUpcard.TWO,
    "3": DealerUpcard.THREE,
    "4": DealerUpcard.FOUR,
    "5": DealerUpcard.FIVE,
    "6": DealerUpcard.SIX,
    "7": DealerUpcard.SEVEN,
    "8": DealerUpcard.EIGHT,
    "9": DealerUpcard.NINE,
    "10": DealerUpcard.TEN,
    "A": DealerUpcard.ACE,
}


def _mapping(raw: object, label: str) -> dict[str, Any]:
    if not isinstance(raw, dict) or not all(isinstance(key, str) for key in raw):
        raise StrategyDatasetError(f"{label} must be a mapping")
    return cast(dict[str, Any], raw)


def _text(data: dict[str, Any], key: str, label: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise StrategyDatasetError(f"{label}.{key} must be non-empty text")
    return value


def _text_tuple(data: dict[str, Any], key: str, label: str) -> tuple[str, ...]:
    value = data.get(key)
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise StrategyDatasetError(f"{label}.{key} must be a list of text values")
    return tuple(cast(list[str], value))
