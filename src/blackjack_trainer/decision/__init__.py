"""Decision-domain primitives for cards, shoes, hands, and rules."""

from blackjack_trainer.decision.actions import Action, LegalActions
from blackjack_trainer.decision.cards import Card, Rank, Suit
from blackjack_trainer.decision.hand import (
    Hand,
    HandCompletion,
    HandEvaluation,
    HandEvaluator,
)
from blackjack_trainer.decision.rules import GameRules
from blackjack_trainer.decision.shoe import InitialDeal, RoundShoe, Shoe
from blackjack_trainer.decision.state import (
    DealerUpcard,
    HandCategory,
    NormalizedDecisionState,
)
from blackjack_trainer.decision.strategy_data import (
    StrategyActionCode,
    StrategyCell,
    StrategyDataset,
    StrategyDatasetError,
    StrategyDatasetManifest,
    StrategyMatrixManifest,
    load_strategy_dataset,
    load_strategy_dataset_manifest,
)

__all__ = [
    "Card",
    "Action",
    "DealerUpcard",
    "GameRules",
    "Hand",
    "HandCategory",
    "HandCompletion",
    "HandEvaluation",
    "HandEvaluator",
    "InitialDeal",
    "LegalActions",
    "NormalizedDecisionState",
    "Rank",
    "RoundShoe",
    "Shoe",
    "StrategyActionCode",
    "StrategyCell",
    "StrategyDataset",
    "StrategyDatasetError",
    "StrategyDatasetManifest",
    "StrategyMatrixManifest",
    "Suit",
    "load_strategy_dataset",
    "load_strategy_dataset_manifest",
]
