from dataclasses import dataclass
from enum import StrEnum


class Action(StrEnum):
    HIT = "H"
    STAND = "S"
    DOUBLE = "D"
    SPLIT = "P"
    SURRENDER = "R"


@dataclass(frozen=True)
class LegalActions:
    main: frozenset[Action]
