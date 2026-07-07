import random
from dataclasses import dataclass
from typing import Tuple, Dict

@dataclass
class Game:
    name: str
    description: str
    T: float
    R: float
    P: float
    S: float

    def get_payoffs(self, move1: str, move2: str) -> Tuple[float, float]:
        if move1 == "Cooperate" and move2 == "Cooperate":
            return self.R, self.R
        elif move1 == "Defect" and move2 == "Cooperate":
            return self.T, self.S
        elif move1 == "Cooperate" and move2 == "Defect":
            return self.S, self.T
        elif move1 == "Defect" and move2 == "Defect":
            return self.P, self.P
        else:
            raise ValueError(f"Invalid moves: {move1}, {move2}")

    def play_round(self, intended_move1: str, intended_move2: str, noise: float = 0.0) -> Tuple[str, str, float, float]:
        actual_move1 = intended_move1
        actual_move2 = intended_move2

        if noise > 0.0:
            if random.random() < noise:
                actual_move1 = "Defect" if intended_move1 == "Cooperate" else "Cooperate"
            if random.random() < noise:
                actual_move2 = "Defect" if intended_move2 == "Cooperate" else "Cooperate"

        score1, score2 = self.get_payoffs(actual_move1, actual_move2)
        return actual_move1, actual_move2, score1, score2

    def to_dict(self) -> Dict[str, float]:
        return {
            "name": self.name,
            "description": self.description,
            "T": self.T,
            "R": self.R,
            "P": self.P,
            "S": self.S
        }


PRISONERS_DILEMMA = Game(
    name="Prisoner's Dilemma",
    description="Temptation exceeds reward; mutual defect is suboptimal.",
    T=5.0, R=3.0, P=1.0, S=0.0
)

CHICKEN = Game(
    name="Chicken",
    description="Mutual defection yields worst outcome.",
    T=5.0, R=3.0, P=0.0, S=1.0
)

STAG_HUNT = Game(
    name="Stag Hunt",
    description="Mutual cooperation yields highest reward.",
    T=3.0, R=5.0, P=2.0, S=0.0
)

AVAILABLE_GAMES = {
    "1": PRISONERS_DILEMMA,
    "2": CHICKEN,
    "3": STAG_HUNT
}
