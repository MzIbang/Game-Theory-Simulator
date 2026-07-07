from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Any
import copy
from games import Game
from strategies import Strategy

@dataclass
class MatchResult:
    player1_name: str
    player2_name: str
    player1_score: float
    player2_score: float
    rounds: int
    history1: List[str] = field(default_factory=list)
    history2: List[str] = field(default_factory=list)
    actual_history1: List[str] = field(default_factory=list)
    actual_history2: List[str] = field(default_factory=list)

    @property
    def player1_coop_rate(self) -> float:
        if not self.actual_history1:
            return 0.0
        return self.actual_history1.count("Cooperate") / len(self.actual_history1)

    @property
    def player2_coop_rate(self) -> float:
        if not self.actual_history2:
            return 0.0
        return self.actual_history2.count("Cooperate") / len(self.actual_history2)

    @property
    def winner(self) -> str:
        if self.player1_score > self.player2_score:
            return self.player1_name
        elif self.player2_score > self.player1_score:
            return self.player2_name
        return "Draw"


class MatchEngine:
    # Run H2H matches
    @staticmethod
    def run_match(strat1: Strategy, strat2: Strategy, game: Game, rounds: int = 200, noise: float = 0.0) -> MatchResult:
        strat1.reset()
        strat2.reset()

        history1 = []
        history2 = []
        actual_history1 = []
        actual_history2 = []
        score1 = 0.0
        score2 = 0.0

        for _ in range(rounds):
            move1 = strat1.play(actual_history1, actual_history2, game)
            move2 = strat2.play(actual_history2, actual_history1, game)

            act1, act2, s1, s2 = game.play_round(move1, move2, noise)

            history1.append(move1)
            history2.append(move2)
            actual_history1.append(act1)
            actual_history2.append(act2)

            score1 += s1
            score2 += s2

        return MatchResult(
            player1_name=strat1.name,
            player2_name=strat2.name,
            player1_score=score1,
            player2_score=score2,
            rounds=rounds,
            history1=history1,
            history2=history2,
            actual_history1=actual_history1,
            actual_history2=actual_history2
        )


@dataclass
class TournamentResult:
    game: Game
    rounds_per_match: int
    repetitions: int
    noise: float
    leaderboard: List[Dict[str, Any]]
    score_matrix: Dict[str, Dict[str, float]]
    matches: List[MatchResult]


class TournamentEngine:
    # Run roundrobin
    @staticmethod
    def run_tournament(strategies: List[Strategy], game: Game, rounds: int = 200, repetitions: int = 5, noise: float = 0.0, self_play: bool = True) -> TournamentResult:
        n = len(strategies)
        total_scores = {s.name: 0.0 for s in strategies}
        total_rounds = {s.name: 0 for s in strategies}
        wins = {s.name: 0 for s in strategies}
        losses = {s.name: 0 for s in strategies}
        draws = {s.name: 0 for s in strategies}
        coop_counts = {s.name: 0 for s in strategies}
        
        score_matrix = {s1.name: {s2.name: 0.0 for s2 in strategies} for s1 in strategies}
        all_matches = []

        for i in range(n):
            for j in range(i, n):
                if i == j and not self_play:
                    continue
                
                s1 = strategies[i]
                s2 = strategies[j]

                s1_rep_score = 0.0
                s2_rep_score = 0.0
                
                for _ in range(repetitions):
                    res = MatchEngine.run_match(s1, s2, game, rounds, noise)
                    all_matches.append(res)

                    s1_rep_score += res.player1_score
                    s2_rep_score += res.player2_score

                    total_scores[s1.name] += res.player1_score
                    total_rounds[s1.name] += res.rounds
                    coop_counts[s1.name] += res.actual_history1.count("Cooperate")

                    if i != j:
                        total_scores[s2.name] += res.player2_score
                        total_rounds[s2.name] += res.rounds
                        coop_counts[s2.name] += res.actual_history2.count("Cooperate")

                    if res.player1_score > res.player2_score:
                        wins[s1.name] += 1
                        if i != j:
                            losses[s2.name] += 1
                    elif res.player2_score > res.player1_score:
                        if i != j:
                            wins[s2.name] += 1
                        losses[s1.name] += 1
                    else:
                        draws[s1.name] += 1
                        if i != j:
                            draws[s2.name] += 1

                score_matrix[s1.name][s2.name] = s1_rep_score / repetitions
                if i != j:
                    score_matrix[s2.name][s1.name] = s2_rep_score / repetitions

        leaderboard = []
        for s in strategies:
            name = s.name
            t_rounds = max(1, total_rounds[name])
            avg_score = total_scores[name] / t_rounds
            coop_rate = (coop_counts[name] / t_rounds) * 100.0
            
            leaderboard.append({
                "name": name,
                "total_score": round(total_scores[name], 2),
                "avg_score_per_round": round(avg_score, 3),
                "wins": wins[name],
                "draws": draws[name],
                "losses": losses[name],
                "coop_rate": round(coop_rate, 1)
            })

        leaderboard.sort(key=lambda x: x["total_score"], reverse=True)
        for rank, entry in enumerate(leaderboard, start=1):
            entry["rank"] = rank

        return TournamentResult(
            game=game,
            rounds_per_match=rounds,
            repetitions=repetitions,
            noise=noise,
            leaderboard=leaderboard,
            score_matrix=score_matrix,
            matches=all_matches
        )


@dataclass
class EcologicalResult:
    game: Game
    generations: int
    strategy_names: List[str]
    population_history: List[Dict[str, int]]
    initial_population: int


class EcologicalEngine:
    # Run evolution
    @staticmethod
    def run_evolution(strategies: List[Strategy], game: Game, rounds: int = 100, generations: int = 50, initial_pop: int = 10, noise: float = 0.0) -> EcologicalResult:
        tourney = TournamentEngine.run_tournament(strategies, game, rounds=rounds, repetitions=3, noise=noise, self_play=True)
        matrix = tourney.score_matrix

        strat_names = [s.name for s in strategies]
        pop = {name: initial_pop for name in strat_names}
        total_pop = sum(pop.values())

        history = [copy.deepcopy(pop)]

        for _ in range(generations):
            fitness = {}
            total_fitness = 0.0

            for s1 in strat_names:
                if pop[s1] <= 0:
                    fitness[s1] = 0.0
                    continue
                
                indiv_payoff = 0.0
                for s2 in strat_names:
                    if pop[s2] > 0:
                        count = pop[s2]
                        indiv_payoff += count * matrix[s1][s2]
                
                s1_total_payoff = max(0.0, indiv_payoff * pop[s1])
                fitness[s1] = s1_total_payoff
                total_fitness += s1_total_payoff

            if total_fitness <= 0:
                break

            new_pop = {}
            current_total_assigned = 0
            
            for s1 in strat_names:
                if pop[s1] > 0 and fitness[s1] > 0:
                    share = fitness[s1] / total_fitness
                    next_count = int(round(total_pop * share))
                    new_pop[s1] = next_count
                    current_total_assigned += next_count
                else:
                    new_pop[s1] = 0

            diff = total_pop - current_total_assigned
            if diff != 0:
                survivors = sorted([s for s in strat_names if new_pop[s] > 0], key=lambda x: new_pop[x], reverse=True)
                if survivors:
                    new_pop[survivors[0]] = max(0, new_pop[survivors[0]] + diff)

            pop = new_pop
            history.append(copy.deepcopy(pop))

            surviving_count = sum(1 for c in pop.values() if c > 0)
            if surviving_count <= 1:
                break

        return EcologicalResult(
            game=game,
            generations=len(history) - 1,
            strategy_names=strat_names,
            population_history=history,
            initial_population=initial_pop
        )
