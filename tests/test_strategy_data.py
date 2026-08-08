import pytest

from blackjack_trainer.decision import (
    Action,
    DealerUpcard,
    HandCategory,
    LegalActions,
    NormalizedDecisionState,
    StrategyActionCode,
    StrategyDatasetError,
    StrategyEngine,
    load_strategy_dataset,
    load_strategy_dataset_manifest,
)
from blackjack_trainer.profile import load_training_profile


@pytest.mark.parametrize(
    ("code", "preferred_action"),
    [
        ("H", Action.HIT),
        ("S", Action.STAND),
        ("D", Action.DOUBLE),
        ("P", Action.SPLIT),
        ("R", Action.SURRENDER),
    ],
)
def test_unconditional_strategy_action_codes_parse_to_single_actions(
    code: str,
    preferred_action: Action,
) -> None:
    parsed = StrategyActionCode.parse(code)

    assert parsed.code == code
    assert parsed.preferred_action is preferred_action
    assert parsed.fallback_action is None


@pytest.mark.parametrize(
    ("code", "preferred_action", "fallback_action"),
    [
        ("Dh", Action.DOUBLE, Action.HIT),
        ("Ds", Action.DOUBLE, Action.STAND),
        ("Rh", Action.SURRENDER, Action.HIT),
        ("Rs", Action.SURRENDER, Action.STAND),
    ],
)
def test_conditional_strategy_action_codes_parse_declared_fallbacks(
    code: str,
    preferred_action: Action,
    fallback_action: Action,
) -> None:
    parsed = StrategyActionCode.parse(code)

    assert parsed.code == code
    assert parsed.preferred_action is preferred_action
    assert parsed.fallback_action is fallback_action


@pytest.mark.parametrize("code", ["", "X", "HD", "DP", "dh", "Ph"])
def test_unknown_strategy_action_codes_are_rejected(code: str) -> None:
    with pytest.raises(StrategyDatasetError, match=f"unknown strategy action code {code!r}"):
        StrategyActionCode.parse(code)


def test_default_strategy_dataset_manifest_matches_locked_training_profile() -> None:
    profile = load_training_profile()
    manifest = load_strategy_dataset_manifest()

    manifest.assert_compatible_with(profile)

    assert manifest.identifier == "lisbon-6-deck-csm-standard"
    assert manifest.version == "0.0.0"
    assert manifest.status == "PENDING_REVIEW"
    assert manifest.ruleset_version == "0.1.0"
    assert set(manifest.action_codes) == {"H", "S", "D", "P", "R", "Dh", "Ds", "Rh", "Rs"}
    assert manifest.action_codes["Dh"].fallback_action is Action.HIT
    assert set(manifest.matrices) == {"hard", "soft", "pair", "side_decisions"}
    assert manifest.matrices["hard"].path == "matrices/hard.csv"


def test_default_strategy_dataset_skeleton_loads_without_strategy_cells() -> None:
    dataset = load_strategy_dataset()

    dataset.manifest.assert_compatible_with(load_training_profile())

    assert dataset.cells == ()


def test_strategy_dataset_loads_non_empty_matrix_cells(tmp_path) -> None:
    manifest_path = tmp_path / "manifest.yaml"
    (tmp_path / "hard.csv").write_text(
        "player_value,2,10,A\n16,S,Rh,\n",
        encoding="utf-8",
    )
    manifest_path.write_text(
        """
strategy_dataset:
  id: test
  version: 0.0.0
  status: PENDING_REVIEW
  ruleset_version: 0.1.0
  source_record: test
action_codes:
  - S
  - Rh
matrices:
  hard:
    path: hard.csv
    required_columns: [player_value, "2", "10", A]
""",
        encoding="utf-8",
    )

    dataset = load_strategy_dataset(manifest_path)

    assert [cell.state for cell in dataset.cells] == [
        NormalizedDecisionState(
            hand_category=HandCategory.HARD,
            player_value=16,
            dealer_upcard=DealerUpcard.TWO,
        ),
        NormalizedDecisionState(
            hand_category=HandCategory.HARD,
            player_value=16,
            dealer_upcard=DealerUpcard.TEN,
        ),
    ]
    assert dataset.cells[0].action_code.preferred_action is Action.STAND
    assert dataset.cells[1].action_code.preferred_action is Action.SURRENDER
    assert dataset.cells[1].action_code.fallback_action is Action.HIT


def test_strategy_dataset_rejects_unknown_matrix_cell_action_code(tmp_path) -> None:
    manifest_path = tmp_path / "manifest.yaml"
    (tmp_path / "hard.csv").write_text(
        "player_value,2\n16,X\n",
        encoding="utf-8",
    )
    manifest_path.write_text(
        """
strategy_dataset:
  id: test
  version: 0.0.0
  status: PENDING_REVIEW
  ruleset_version: 0.1.0
  source_record: test
action_codes:
  - H
matrices:
  hard:
    path: hard.csv
    required_columns: [player_value, "2"]
""",
        encoding="utf-8",
    )

    with pytest.raises(StrategyDatasetError, match="unknown strategy action code 'X'"):
        load_strategy_dataset(manifest_path)


def test_strategy_dataset_rejects_duplicate_strategy_cells(tmp_path) -> None:
    manifest_path = tmp_path / "manifest.yaml"
    (tmp_path / "hard.csv").write_text(
        "player_value,2\n16,S\n16,H\n",
        encoding="utf-8",
    )
    manifest_path.write_text(
        """
strategy_dataset:
  id: test
  version: 0.0.0
  status: PENDING_REVIEW
  ruleset_version: 0.1.0
  source_record: test
action_codes:
  - H
  - S
matrices:
  hard:
    path: hard.csv
    required_columns: [player_value, "2"]
""",
        encoding="utf-8",
    )

    with pytest.raises(
        StrategyDatasetError,
        match="duplicate strategy cell hard 16 vs 2",
    ):
        load_strategy_dataset(manifest_path)


def test_strategy_engine_returns_preferred_action_when_it_is_legal(tmp_path) -> None:
    dataset = _load_single_hard_cell_dataset(tmp_path, "16,S")
    engine = StrategyEngine(dataset)

    decision = engine.lookup(
        NormalizedDecisionState(
            hand_category=HandCategory.HARD,
            player_value=16,
            dealer_upcard=DealerUpcard.TWO,
        ),
        legal_actions=LegalActions(main=frozenset({Action.HIT, Action.STAND})),
    )

    assert decision.selected_action is Action.STAND
    assert decision.action_code.preferred_action is Action.STAND
    assert not decision.used_fallback


def test_strategy_engine_uses_declared_fallback_when_preferred_action_is_illegal(
    tmp_path,
) -> None:
    dataset = _load_single_hard_cell_dataset(tmp_path, "16,Dh")
    engine = StrategyEngine(dataset)

    decision = engine.lookup(
        NormalizedDecisionState(
            hand_category=HandCategory.HARD,
            player_value=16,
            dealer_upcard=DealerUpcard.TWO,
        ),
        legal_actions=LegalActions(main=frozenset({Action.HIT, Action.STAND})),
    )

    assert decision.selected_action is Action.HIT
    assert decision.action_code.preferred_action is Action.DOUBLE
    assert decision.action_code.fallback_action is Action.HIT
    assert decision.used_fallback


def test_strategy_engine_rejects_missing_strategy_cells() -> None:
    engine = StrategyEngine(load_strategy_dataset())

    with pytest.raises(
        StrategyDatasetError,
        match="strategy cell hard 16 vs 10 is missing",
    ):
        engine.lookup(
            NormalizedDecisionState(
                hand_category=HandCategory.HARD,
                player_value=16,
                dealer_upcard=DealerUpcard.TEN,
            ),
            legal_actions=LegalActions(main=frozenset({Action.HIT, Action.STAND})),
        )


def test_strategy_engine_rejects_illegal_preferred_action_without_fallback(tmp_path) -> None:
    dataset = _load_single_hard_cell_dataset(tmp_path, "16,D")
    engine = StrategyEngine(dataset)

    with pytest.raises(
        StrategyDatasetError,
        match="strategy cell hard 16 vs 2 prefers D but it is not legal and has no fallback",
    ):
        engine.lookup(
            NormalizedDecisionState(
                hand_category=HandCategory.HARD,
                player_value=16,
                dealer_upcard=DealerUpcard.TWO,
            ),
            legal_actions=LegalActions(main=frozenset({Action.HIT, Action.STAND})),
        )


def test_strategy_engine_rejects_illegal_declared_fallback(tmp_path) -> None:
    dataset = _load_single_hard_cell_dataset(tmp_path, "16,Dh")
    engine = StrategyEngine(dataset)

    with pytest.raises(
        StrategyDatasetError,
        match="strategy cell hard 16 vs 2 fallback H is not legal",
    ):
        engine.lookup(
            NormalizedDecisionState(
                hand_category=HandCategory.HARD,
                player_value=16,
                dealer_upcard=DealerUpcard.TWO,
            ),
            legal_actions=LegalActions(main=frozenset({Action.STAND})),
        )


def test_manifest_rejects_unknown_declared_action_code(tmp_path) -> None:
    manifest_path = tmp_path / "manifest.yaml"
    manifest_path.write_text(
        """
strategy_dataset:
  id: test
  version: 0.0.0
  status: PENDING_REVIEW
  ruleset_version: 0.1.0
  source_record: test
action_codes:
  - H
  - X
matrices: {}
""",
        encoding="utf-8",
    )

    with pytest.raises(StrategyDatasetError, match="unknown strategy action code 'X'"):
        load_strategy_dataset_manifest(manifest_path)


def test_manifest_rejects_incompatible_training_profile_binding(tmp_path) -> None:
    manifest_path = tmp_path / "manifest.yaml"
    manifest_path.write_text(
        """
strategy_dataset:
  id: wrong-dataset
  version: 0.0.0
  status: PENDING_REVIEW
  ruleset_version: 0.1.0
  source_record: test
action_codes:
  - H
matrices: {}
""",
        encoding="utf-8",
    )
    manifest = load_strategy_dataset_manifest(manifest_path)

    with pytest.raises(
        StrategyDatasetError,
        match="strategy dataset id wrong-dataset does not match profile binding",
    ):
        manifest.assert_compatible_with(load_training_profile())


def test_manifest_rejects_matrix_csv_header_mismatch(tmp_path) -> None:
    manifest_path = tmp_path / "manifest.yaml"
    (tmp_path / "hard.csv").write_text("player_value,3\n", encoding="utf-8")
    manifest_path.write_text(
        """
strategy_dataset:
  id: test
  version: 0.0.0
  status: PENDING_REVIEW
  ruleset_version: 0.1.0
  source_record: test
action_codes:
  - H
matrices:
  hard:
    path: hard.csv
    required_columns: [player_value, "2"]
""",
        encoding="utf-8",
    )

    with pytest.raises(
        StrategyDatasetError,
        match="matrix hard CSV header does not match required_columns",
    ):
        load_strategy_dataset_manifest(manifest_path)


def _load_single_hard_cell_dataset(tmp_path, row: str):
    manifest_path = tmp_path / "manifest.yaml"
    (tmp_path / "hard.csv").write_text(
        f"player_value,2\n{row}\n",
        encoding="utf-8",
    )
    manifest_path.write_text(
        """
strategy_dataset:
  id: test
  version: 0.0.0
  status: PENDING_REVIEW
  ruleset_version: 0.1.0
  source_record: test
action_codes:
  - H
  - S
  - D
  - Dh
matrices:
  hard:
    path: hard.csv
    required_columns: [player_value, "2"]
""",
        encoding="utf-8",
    )
    return load_strategy_dataset(manifest_path)
