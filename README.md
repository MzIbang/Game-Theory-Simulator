# Game Theory Simulator

A modern, minimalist desktop application for simulating and visualizing classical game theory models. Built with Python and Dear PyGui, this simulator explores cooperation, retaliation, and evolutionary dynamics across different mathematical games.

---

## Features

### 1. Round-Robin Tournament
Simulate round-robin tournaments where every strategy competes against every other strategy.
- Customize number of rounds, repetitions, and noise (error rate in executing moves).
- View a comprehensive Leaderboard with total scores, average payoffs, win/draw/loss records, and cooperation rates.
- Inspect the Head-to-Head Payoff Matrix to see exact average scores between specific strategies.

![Tournament Screenshot](https://github.com/user-attachments/assets/a1322cb6-203e-4849-a996-c7ce4ea844e0)

### 2. Evolutionary Sandbox
Observe how strategies survive and evolve over generations using replicator dynamics.
- Strategies reproduction is proportional to their payoff fitness against the current population.
- Track real-time Population Trajectory Charts to see which strategies thrive, survive, or go extinct over time.
- Step through evolution generation-by-generation or run full simulations instantly.

![Evolution Sandbox Screenshot](https://github.com/user-attachments/assets/5fca8916-9806-43c7-a901-68a46ce360f4)

### 3. Head-to-Head Arena
Pit any two specific strategies against each other in a controlled 1-on-1 match.
- Analyze turn-by-turn move history and cooperation percentages.
- Test how specific deterministic or probabilistic strategies interact under noisy conditions.

![Head-to-Head Screenshot](https://github.com/user-attachments/assets/743ee351-2df3-4004-808e-e410ee41a701)

### 4. Human vs AI
Play directly against the computer in an interactive test of strategy and psychology.
- Choose any specific AI strategy to play against.
- Mystery AI Mode: Select *"Mystery AI (Random Opponent)"* to play against a secretly chosen algorithm! Watch their moves round-by-round, deduce their psychological rules, and click Reveal Mystery Opponent whenever you want to check your answer.

![Human vs AI Screenshot](https://github.com/user-attachments/assets/33e5d363-9386-4510-8115-07c87f181c1f)

### 5. Export Reports
Generate permanent records of your simulation experiments.
- One-click export to clean CSV data files (`tournament_leaderboard.csv`, `tournament_matrix.csv`, `evolution_history.csv`).
- Generates a standalone, styled HTML Report with interactive charts for easy viewing and sharing.

---

## Supported Games

| Game | Description | Payoff Structure (T, R, P, S) |
| :--- | :--- | :--- |
| **Prisoner's Dilemma** | The classic paradox of cooperation vs. self-interest. | Temptation > Reward > Punishment > Sucker |
| **Chicken** *(Hawk-Dove)* | A game of brinkmanship and mutual disaster avoidance. | Temptation > Reward > Sucker > Punishment |
| **Stag Hunt** | A trust dilemma requiring mutual cooperation for the highest reward. | Reward > Temptation > Punishment > Sucker |

---

## Available Strategies (20 Total)

### Deterministic & Classical
- **Always Cooperate / Always Defect**: Baseline pure strategies.
- **Tit for Tat**: Starts cooperative, then mirrors the opponent's previous move.
- **Tit for Two Tats**: Forgives one defection, retaliates only after two consecutive defections.
- **Two Tits for Tat**: Retaliates twice for every single defection.
- **Grudger *(Grim Trigger)***: Cooperates until defected against once, then defects forever.
- **Pavlov *(Win-Stay, Lose-Shift)***: Repeats previous move if it yielded a good payoff; changes move otherwise.
- **Joss**: Sneaky Tit for Tat that randomly defects 10% of the time to try and exploit cooperators.
- **Generous Tit for Tat**: Forgives defections with a 10% probability to prevent endless retaliation cycles in noisy environments.
- **Suspicious Tit for Tat**: Starts by defecting on round 1, then plays Tit for Tat.
- **Adaptive**: Starts with C, C, C, D, D, D, then chooses the move with the highest historical average payoff.
- **Gradual**: Retaliates to the *n*-th defection with *n* consecutive defections, followed by 2 cooperations to calm down.
- **Soft Grudger**: Punishes defection with 4 defections, followed by 2 cooperations to restore trust.
- **Prober**: Plays D, C, C initially; defects continuously if opponent didn't retaliate, otherwise plays Tit for Tat.
- **Detective**: Plays C, D, C, C initially; plays Tit for Tat if retaliated against, otherwise exploits by defecting.

### Probabilistic & Randomized
- **Random *(Coin Flip)***: Cooperates or defects with a 50/50 probability.
- **Mostly Cooperate**: Cooperates 75% of the time, defects 25% of the time.
- **Mostly Defect**: Defects 75% of the time, cooperates 25% of the time.
- **Random Retaliator**: Cooperates initially, but upon being defected against has a 50% chance to retaliate and 50% chance to forgive.
- **Unpredictable Tit for Tat**: Plays standard Tit for Tat 80% of the time and chooses a random move 20% of the time.

---

## 🚀 Installation & Usage

### Prerequisites
- **Python 3.8+**

### 1. Install Dependencies
Clone the repository and install the required GUI library:
```bash
pip install dearpygui
```

### 2. Run the Simulator
#### On Windows (Recommended Quick Start)
Simply double-click the included batch launcher:
```bash
start_simulator.bat
```
*(Note: The launcher automatically runs the application cleanly without leaving a black terminal window open!)*

#### From Command Line / Terminal
```bash
python main.py
```

---

## 📁 Project Structure

```text
├── main.py               # Application entrypoint & GUI launcher
├── gui.py                # Dear PyGui interface & state management
├── engine.py             # Match, Tournament, and Evolutionary engines
├── strategies.py         # 20 classical and probabilistic strategy classes
├── games.py              # Payoff matrices for PD, Chicken, and Stag Hunt
├── reporter.py           # CSV and HTML report generation
├── start_simulator.bat   # Windows quick launcher (terminal-hidden)
└── .gitignore            # Git ignore configuration
```

---

## 📝 License
This project is open-source and available under the MIT License.