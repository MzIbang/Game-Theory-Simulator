import random
from typing import List
from games import Game

class Strategy:
    name: str = "Base"
    description: str = "Abstract strategy."
    author: str = "Unknown"

    def __init__(self):
        self.reset()

    def reset(self):
        pass

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        raise NotImplementedError

    def __str__(self):
        return self.name

    def __repr__(self):
        return self.name


class AlwaysCooperate(Strategy):
    name = "Always Cooperate"
    description = "Always plays Cooperate."
    author = "Classic"

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        return "Cooperate"


class AlwaysDefect(Strategy):
    name = "Always Defect"
    description = "Always plays Defect."
    author = "Classic"

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        return "Defect"


class TitForTat(Strategy):
    name = "Tit for Tat"
    description = "Cooperates on first move, then copies opponent's previous move."
    author = "Rapoport"

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        if not opp_history:
            return "Cooperate"
        return opp_history[-1]


class TitForTwoTats(Strategy):
    name = "Tit for Two Tats"
    description = "Defects only if opponent defected twice in a row."
    author = "Maynard Smith"

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        if len(opp_history) < 2:
            return "Cooperate"
        if opp_history[-1] == "Defect" and opp_history[-2] == "Defect":
            return "Defect"
        return "Cooperate"


class TwoTitsForTat(Strategy):
    name = "Two Tits for Tat"
    description = "Defects twice for every single defection by opponent."
    author = "Classic"

    def __init__(self):
        super().__init__()
        self.retaliation_counter = 0

    def reset(self):
        self.retaliation_counter = 0

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        if opp_history and opp_history[-1] == "Defect":
            self.retaliation_counter = 2
        
        if self.retaliation_counter > 0:
            self.retaliation_counter -= 1
            return "Defect"
        return "Cooperate"


class Grudger(Strategy):
    name = "Grudger"
    description = "Cooperates until opponent defects once, then defects forever."
    author = "Friedman"

    def __init__(self):
        super().__init__()
        self.grudge = False

    def reset(self):
        self.grudge = False

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        if opp_history and opp_history[-1] == "Defect":
            self.grudge = True
        return "Defect" if self.grudge else "Cooperate"


class Pavlov(Strategy):
    name = "Pavlov"
    description = "Repeats last move if payoff was good, switches if payoff was poor."
    author = "Nowak & Sigmund"

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        if not my_history or not opp_history:
            return "Cooperate"
        
        my_last = my_history[-1]
        opp_last = opp_history[-1]
        score, _ = game.get_payoffs(my_last, opp_last)
        
        payoffs = sorted([game.R, game.T, game.P, game.S], reverse=True)
        good_payoffs = payoffs[:2]
        
        if score in good_payoffs:
            return my_last
        else:
            return "Defect" if my_last == "Cooperate" else "Cooperate"


class Joss(Strategy):
    name = "Joss"
    description = "Plays Tit for Tat, but randomly defects 10 percent of the time."
    author = "Joss"

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        if not opp_history:
            return "Cooperate"
        if opp_history[-1] == "Defect":
            return "Defect"
        return "Defect" if random.random() < 0.10 else "Cooperate"


class RandomStrategy(Strategy):
    name = "Random"
    description = "Randomly chooses Cooperate or Defect."
    author = "Classic"

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        return random.choice(["Cooperate", "Defect"])


class GenerousTitForTat(Strategy):
    name = "Generous Tit for Tat"
    description = "Plays Tit for Tat, but forgives defection 10 percent of the time."
    author = "Nowak & Sigmund"

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        if not opp_history:
            return "Cooperate"
        if opp_history[-1] == "Defect":
            return "Cooperate" if random.random() < 0.10 else "Defect"
        return "Cooperate"


class SuspiciousTitForTat(Strategy):
    name = "Suspicious Tit for Tat"
    description = "Defects on first move, then plays Tit for Tat."
    author = "Hilbe"

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        if not opp_history:
            return "Defect"
        return opp_history[-1]


class Adaptive(Strategy):
    name = "Adaptive"
    description = "Plays initial sequence, then plays move with highest historical average."
    author = "Classic"

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        round_num = len(my_history)
        initial_sequence = ["Cooperate", "Cooperate", "Defect", "Defect", "Cooperate", "Cooperate"]
        if round_num < len(initial_sequence):
            return initial_sequence[round_num]
        
        c_scores = []
        d_scores = []
        for my_m, opp_m in zip(my_history, opp_history):
            sc, _ = game.get_payoffs(my_m, opp_m)
            if my_m == "Cooperate":
                c_scores.append(sc)
            else:
                d_scores.append(sc)
                
        avg_c = sum(c_scores) / len(c_scores) if c_scores else 0
        avg_d = sum(d_scores) / len(d_scores) if d_scores else 0
        
        return "Cooperate" if avg_c >= avg_d else "Defect"


class Gradual(Strategy):
    name = "Gradual"
    description = "Retaliates to n-th defection with n defections, followed by 2 cooperations."
    author = "Beauchemin"

    def __init__(self):
        super().__init__()
        self.defect_count = 0
        self.punish_remaining = 0
        self.calm_remaining = 0

    def reset(self):
        self.defect_count = 0
        self.punish_remaining = 0
        self.calm_remaining = 0

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        if opp_history and opp_history[-1] == "Defect" and self.punish_remaining == 0 and self.calm_remaining == 0:
            self.defect_count += 1
            self.punish_remaining = self.defect_count
            self.calm_remaining = 2

        if self.punish_remaining > 0:
            self.punish_remaining -= 1
            return "Defect"
        elif self.calm_remaining > 0:
            self.calm_remaining -= 1
            return "Cooperate"
        return "Cooperate"


class SoftGrudger(Strategy):
    name = "Soft Grudger"
    description = "Punishes defection with 4 defections, then 2 cooperations to reset."
    author = "Classic"

    def __init__(self):
        super().__init__()
        self.punish_timer = 0
        self.calm_timer = 0

    def reset(self):
        self.punish_timer = 0
        self.calm_timer = 0

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        if opp_history and opp_history[-1] == "Defect" and self.punish_timer == 0 and self.calm_timer == 0:
            self.punish_timer = 4
            self.calm_timer = 2

        if self.punish_timer > 0:
            self.punish_timer -= 1
            return "Defect"
        elif self.calm_timer > 0:
            self.calm_timer -= 1
            return "Cooperate"
        return "Cooperate"


class Prober(Strategy):
    name = "Prober"
    description = "Plays D, C, C initially. Exploit if opponent did not retaliate."
    author = "Classic"

    def __init__(self):
        super().__init__()
        self.exploiting = False

    def reset(self):
        self.exploiting = False

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        round_num = len(my_history)
        if round_num == 0:
            return "Defect"
        elif round_num in [1, 2]:
            return "Cooperate"
        elif round_num == 3:
            if opp_history[1] == "Defect" or opp_history[2] == "Defect":
                self.exploiting = False
            else:
                self.exploiting = True
        
        if self.exploiting:
            return "Defect"
        else:
            return opp_history[-1]


class Detective(Strategy):
    name = "Detective"
    description = "Plays C, D, C, C initially. Plays Tit for Tat if retaliated, else Defects."
    author = "Case"

    def __init__(self):
        super().__init__()
        self.exploiting = False

    def reset(self):
        self.exploiting = False

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        round_num = len(my_history)
        initial = ["Cooperate", "Defect", "Cooperate", "Cooperate"]
        if round_num < 4:
            return initial[round_num]
        elif round_num == 4:
            if "Defect" in opp_history[:4]:
                self.exploiting = False
            else:
                self.exploiting = True

        if self.exploiting:
            return "Defect"
        else:
            return opp_history[-1]


class MostlyCooperate(Strategy):
    name = "Mostly Cooperate"
    description = "Cooperates 75 percent of the time, defects 25 percent of the time."
    author = "Classic"

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        return "Cooperate" if random.random() < 0.75 else "Defect"


class MostlyDefect(Strategy):
    name = "Mostly Defect"
    description = "Defects 75 percent of the time, cooperates 25 percent of the time."
    author = "Classic"

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        return "Defect" if random.random() < 0.75 else "Cooperate"


class RandomRetaliator(Strategy):
    name = "Random Retaliator"
    description = "Cooperates initially, but when defected against has 50 percent chance to retaliate."
    author = "Classic"

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        if not opp_history:
            return "Cooperate"
        if opp_history[-1] == "Defect":
            return "Defect" if random.random() < 0.50 else "Cooperate"
        return "Cooperate"


class UnpredictableTitForTat(Strategy):
    name = "Unpredictable Tit for Tat"
    description = "Plays Tit for Tat 80 percent of the time and random 20 percent of the time."
    author = "Classic"

    def play(self, my_history: List[str], opp_history: List[str], game: Game) -> str:
        if random.random() < 0.20 or not opp_history:
            return random.choice(["Cooperate", "Defect"])
        return opp_history[-1]


ALL_STRATEGIES = [
    AlwaysCooperate,
    AlwaysDefect,
    TitForTat,
    TitForTwoTats,
    TwoTitsForTat,
    Grudger,
    Pavlov,
    Joss,
    RandomStrategy,
    GenerousTitForTat,
    SuspiciousTitForTat,
    Adaptive,
    Gradual,
    SoftGrudger,
    Prober,
    Detective,
    MostlyCooperate,
    MostlyDefect,
    RandomRetaliator,
    UnpredictableTitForTat
]

def get_all_strategy_instances():
    return [cls() for cls in ALL_STRATEGIES]

