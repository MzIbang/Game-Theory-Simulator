import os
import sys
import random
import copy
from typing import List, Dict, Optional
import dearpygui.dearpygui as dpg

from games import Game, AVAILABLE_GAMES, PRISONERS_DILEMMA
from strategies import Strategy, get_all_strategy_instances
from engine import MatchEngine, TournamentEngine, EcologicalEngine, TournamentResult, EcologicalResult
from reporter import Reporter

class GameTheoryGUI:
    
    def __init__(self):
        self.game: Game = PRISONERS_DILEMMA
        self.strategies: List[Strategy] = get_all_strategy_instances()
        
        self.current_tourney_res: Optional[TournamentResult] = None
        self.current_eco_res: Optional[EcologicalResult] = None
        
        self.eco_pop: Dict[str, int] = {}
        self.eco_history: List[Dict[str, int]] = []
        self.eco_generation: int = 0
        self.eco_matrix: Dict[str, Dict[str, float]] = {}
        
        self.human_score: float = 0.0
        self.ai_score: float = 0.0
        self.human_history: List[str] = []
        self.ai_history: List[str] = []
        self.human_round: int = 1
        self.active_ai_strat: Strategy = self.strategies[2]
        self.is_mystery_ai: bool = False
        
        self.plot_colors = [
            (59, 130, 246, 255), (239, 68, 68, 255), (16, 185, 129, 255), (245, 158, 11, 255),
            (139, 92, 246, 255), (236, 72, 153, 255), (6, 182, 212, 255), (132, 204, 22, 255),
            (249, 115, 22, 255), (99, 102, 241, 255), (20, 184, 166, 255), (217, 70, 239, 255),
            (234, 179, 8, 255), (100, 116, 139, 255), (244, 63, 94, 255), (14, 165, 233, 255)
        ]

    def setup_theme(self):
        with dpg.theme() as global_theme:
            with dpg.theme_component(dpg.mvAll):
                dpg.add_theme_color(dpg.mvThemeCol_WindowBg, (15, 17, 26, 255))
                dpg.add_theme_color(dpg.mvThemeCol_ChildBg, (22, 26, 40, 255))
                dpg.add_theme_color(dpg.mvThemeCol_PopupBg, (25, 30, 45, 255))
                dpg.add_theme_color(dpg.mvThemeCol_Border, (60, 70, 100, 100))
                dpg.add_theme_color(dpg.mvThemeCol_FrameBg, (33, 39, 58, 255))
                dpg.add_theme_color(dpg.mvThemeCol_FrameBgHovered, (45, 55, 80, 255))
                dpg.add_theme_color(dpg.mvThemeCol_FrameBgActive, (60, 70, 105, 255))
                dpg.add_theme_color(dpg.mvThemeCol_TitleBg, (20, 24, 38, 255))
                dpg.add_theme_color(dpg.mvThemeCol_TitleBgActive, (40, 48, 78, 255))
                dpg.add_theme_color(dpg.mvThemeCol_Header, (45, 55, 85, 255))
                dpg.add_theme_color(dpg.mvThemeCol_HeaderHovered, (65, 75, 115, 255))
                dpg.add_theme_color(dpg.mvThemeCol_HeaderActive, (79, 70, 229, 255))
                dpg.add_theme_color(dpg.mvThemeCol_Button, (79, 70, 229, 255))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, (99, 102, 241, 255))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, (67, 56, 202, 255))
                dpg.add_theme_color(dpg.mvThemeCol_Tab, (30, 35, 55, 255))
                dpg.add_theme_color(dpg.mvThemeCol_TabHovered, (79, 70, 229, 255))
                dpg.add_theme_color(dpg.mvThemeCol_TabActive, (63, 81, 181, 255))
                dpg.add_theme_color(dpg.mvThemeCol_Text, (241, 245, 249, 255))
                dpg.add_theme_color(dpg.mvThemeCol_TextDisabled, (148, 163, 184, 255))
                
                dpg.add_theme_style(dpg.mvStyleVar_FrameRounding, 6)
                dpg.add_theme_style(dpg.mvStyleVar_WindowRounding, 8)
                dpg.add_theme_style(dpg.mvStyleVar_ChildRounding, 8)
                dpg.add_theme_style(dpg.mvStyleVar_TabRounding, 6)
                dpg.add_theme_style(dpg.mvStyleVar_ItemSpacing, 10, 8)
                dpg.add_theme_style(dpg.mvStyleVar_FramePadding, 10, 6)
        dpg.bind_theme(global_theme)

        with dpg.theme() as self.green_btn_theme:
            with dpg.theme_component(dpg.mvButton):
                dpg.add_theme_color(dpg.mvThemeCol_Button, (16, 185, 129, 255))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, (52, 211, 153, 255))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, (5, 150, 105, 255))
        
        with dpg.theme() as self.red_btn_theme:
            with dpg.theme_component(dpg.mvButton):
                dpg.add_theme_color(dpg.mvThemeCol_Button, (239, 68, 68, 255))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, (248, 113, 113, 255))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, (220, 38, 38, 255))

    def on_game_change(self, sender, app_data, user_data):
        game_map = {
            "Prisoner's Dilemma": PRISONERS_DILEMMA,
            "Chicken": AVAILABLE_GAMES["2"],
            "Stag Hunt": AVAILABLE_GAMES["3"]
        }
        if app_data in game_map:
            self.game = game_map[app_data]
            dpg.set_value("status_text", f"Active Game: {self.game.name} (T={self.game.T}, R={self.game.R}, P={self.game.P}, S={self.game.S})")

    def run_tournament_cb(self):
        rounds = dpg.get_value("tourney_rounds")
        reps = dpg.get_value("tourney_reps")
        noise = dpg.get_value("tourney_noise") / 100.0
        
        dpg.set_value("status_text", "Running Round-Robin Tournament...")
        
        self.current_tourney_res = TournamentEngine.run_tournament(
            self.strategies, self.game, rounds=rounds, repetitions=reps, noise=noise
        )
        
        dpg.delete_item("tourney_lb_container", children_only=True)
        with dpg.table(parent="tourney_lb_container", header_row=True, resizable=True, borders_innerV=True, borders_outerH=True, borders_outerV=True, row_background=True):
            dpg.add_table_column(label="Rank", width_fixed=True, init_width_or_weight=60)
            dpg.add_table_column(label="Strategy Name")
            dpg.add_table_column(label="Total Score")
            dpg.add_table_column(label="Avg/Round")
            dpg.add_table_column(label="W / D / L")
            dpg.add_table_column(label="Coop Rate")
            
            for row in self.current_tourney_res.leaderboard:
                with dpg.table_row():
                    dpg.add_text(str(row["rank"]))
                    dpg.add_text(row["name"])
                    dpg.add_text(f"{row['total_score']:,.1f}")
                    dpg.add_text(f"{row['avg_score_per_round']:.3f}")
                    dpg.add_text(f"{row['wins']} / {row['draws']} / {row['losses']}")
                    dpg.add_text(f"{row['coop_rate']:.1f}%")

        dpg.delete_item("tourney_matrix_container", children_only=True)
        names = [row["name"] for row in self.current_tourney_res.leaderboard]
        with dpg.table(parent="tourney_matrix_container", header_row=True, resizable=True, scrollX=True, borders_innerH=True, borders_innerV=True, borders_outerH=True, borders_outerV=True):
            dpg.add_table_column(label="Strategy", width_fixed=True, init_width_or_weight=120)
            for name in names:
                dpg.add_table_column(label=name[:8], width_fixed=True, init_width_or_weight=65)
                
            for s1 in names:
                with dpg.table_row():
                    dpg.add_text(s1)
                    for s2 in names:
                        val = self.current_tourney_res.score_matrix[s1].get(s2, 0.0)
                        dpg.add_text(f"{val:.1f}")

        dpg.set_value("status_text", f"Tournament Complete. Winner: {self.current_tourney_res.leaderboard[0]['name']}")

    def export_reports_cb(self):
        if not self.current_tourney_res:
            dpg.set_value("status_text", "Please run a tournament first before exporting.")
            return
            
        out_dir = os.path.abspath("reports")
        Reporter.export_csv(self.current_tourney_res, self.current_eco_res, output_dir=out_dir)
        html_path = os.path.join(out_dir, "report.html")
        Reporter.export_html(self.current_tourney_res, self.current_eco_res, filename=html_path)
        dpg.set_value("status_text", f"Reports exported to: {out_dir}")

    def reset_evolution_cb(self):
        rounds = dpg.get_value("eco_rounds")
        init_pop = dpg.get_value("eco_init_pop")
        noise = dpg.get_value("eco_noise") / 100.0
        
        dpg.set_value("status_text", "Calculating baseline payoff matrix...")
        tourney = TournamentEngine.run_tournament(self.strategies, self.game, rounds=rounds, repetitions=3, noise=noise, self_play=True)
        self.eco_matrix = tourney.score_matrix
        
        strat_names = [s.name for s in self.strategies]
        self.eco_pop = {name: init_pop for name in strat_names}
        self.eco_history = [copy.deepcopy(self.eco_pop)]
        self.eco_generation = 0
        
        self.update_evolution_ui()
        dpg.set_value("status_text", f"Evolution Reset. Generation 0 initialized with {init_pop} individuals per strategy.")

    def step_evolution_cb(self, steps=1):
        if not self.eco_matrix or not self.eco_pop:
            self.reset_evolution_cb()
            
        strat_names = [s.name for s in self.strategies]
        total_pop = sum(self.eco_pop.values())
        
        for _ in range(steps):
            fitness = {}
            total_fitness = 0.0
            
            for s1 in strat_names:
                if self.eco_pop.get(s1, 0) <= 0:
                    fitness[s1] = 0.0
                    continue
                indiv_payoff = 0.0
                for s2 in strat_names:
                    if self.eco_pop.get(s2, 0) > 0:
                        indiv_payoff += self.eco_pop[s2] * self.eco_matrix[s1][s2]
                s1_total_payoff = max(0.0, indiv_payoff * self.eco_pop[s1])
                fitness[s1] = s1_total_payoff
                total_fitness += s1_total_payoff
                
            if total_fitness <= 0:
                break
            
            new_pop = {}
            current_total_assigned = 0
            for s1 in strat_names:
                if self.eco_pop.get(s1, 0) > 0 and fitness[s1] > 0:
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
                
            self.eco_pop = new_pop
            self.eco_history.append(copy.deepcopy(self.eco_pop))
            self.eco_generation += 1

        self.current_eco_res = EcologicalResult(
            game=self.game,
            generations=self.eco_generation,
            strategy_names=strat_names,
            population_history=self.eco_history,
            initial_population=self.eco_history[0].get(strat_names[0], 10)
        )
        
        self.update_evolution_ui()
        dpg.set_value("status_text", f"Evolution simulated up to Generation {self.eco_generation}.")

    def run_full_evolution_cb(self):
        gen_target = dpg.get_value("eco_gen_target")
        self.reset_evolution_cb()
        self.step_evolution_cb(steps=gen_target)

    def update_evolution_ui(self):
        dpg.delete_item("eco_plot_container", children_only=True)
        
        with dpg.plot(label=f"Population Trajectory (Gen 0 to {self.eco_generation})", parent="eco_plot_container", height=420, width=-1, anti_aliased=True):
            dpg.add_plot_legend(location=dpg.mvPlot_Location_NorthEast)
            x_axis = dpg.add_plot_axis(dpg.mvXAxis, label="Generation")
            y_axis = dpg.add_plot_axis(dpg.mvYAxis, label="Population Count")
            
            x_data = list(range(len(self.eco_history)))
            strat_names = [s.name for s in self.strategies]
            
            for idx, name in enumerate(strat_names):
                y_data = [pop.get(name, 0) for pop in self.eco_history]
                if max(y_data) > 0:
                    series = dpg.add_line_series(x_data, y_data, label=name, parent=y_axis)
                    color = self.plot_colors[idx % len(self.plot_colors)]
                    with dpg.theme() as line_theme:
                        with dpg.theme_component(dpg.mvLineSeries):
                            dpg.add_theme_color(dpg.mvPlotCol_Line, color)
                            dpg.add_theme_style(dpg.mvPlotStyleVar_LineWeight, 2.5)
                    dpg.bind_item_theme(series, line_theme)

        dpg.delete_item("eco_table_container", children_only=True)
        with dpg.table(parent="eco_table_container", header_row=True, resizable=True, borders_innerV=True, borders_outerH=True, row_background=True):
            dpg.add_table_column(label="Strategy Name")
            dpg.add_table_column(label="Initial Pop")
            dpg.add_table_column(label="Current Pop")
            dpg.add_table_column(label="Status")
            
            init_pop = self.eco_history[0] if self.eco_history else {}
            curr_pop = self.eco_pop
            sorted_names = sorted([s.name for s in self.strategies], key=lambda x: curr_pop.get(x, 0), reverse=True)
            
            for name in sorted_names:
                with dpg.table_row():
                    dpg.add_text(name)
                    dpg.add_text(str(init_pop.get(name, 0)))
                    c_val = curr_pop.get(name, 0)
                    dpg.add_text(str(c_val))
                    if c_val == 0:
                        dpg.add_text("EXTINCT", color=(239, 68, 68, 255))
                    elif c_val > init_pop.get(name, 0):
                        dpg.add_text("THRIVING", color=(16, 185, 129, 255))
                    else:
                        dpg.add_text("SURVIVING", color=(245, 158, 11, 255))

    def run_h2h_cb(self):
        s1_name = dpg.get_value("h2h_s1_combo")
        s2_name = dpg.get_value("h2h_s2_combo")
        rounds = dpg.get_value("h2h_rounds")
        noise = dpg.get_value("h2h_noise") / 100.0
        
        s1 = next((s for s in self.strategies if s.name == s1_name), self.strategies[0])
        s2 = next((s for s in self.strategies if s.name == s2_name), self.strategies[1])
        
        res = MatchEngine.run_match(s1, s2, self.game, rounds=rounds, noise=noise)
        
        dpg.delete_item("h2h_summary_container", children_only=True)
        with dpg.group(parent="h2h_summary_container"):
            dpg.add_text(f"Match Result: {s1.name} vs {s2.name}", color=(245, 158, 11, 255))
            dpg.add_text(f"Winner: {res.winner}", color=(16, 185, 129, 255) if res.winner != "Draw" else (245, 158, 11, 255))
            dpg.add_text(f"Total Score: {s1.name} ({res.player1_score:,.1f}) | {s2.name} ({res.player2_score:,.1f})")
            dpg.add_text(f"Cooperation Rate: {s1.name} ({res.player1_coop_rate*100:.1f}%) | {s2.name} ({res.player2_coop_rate*100:.1f}%)")

        dpg.delete_item("h2h_log_container", children_only=True)
        with dpg.table(parent="h2h_log_container", header_row=True, resizable=True, scrollY=True, height=350, borders_innerH=True, borders_innerV=True, borders_outerH=True, row_background=True):
            dpg.add_table_column(label="Round", width_fixed=True, init_width_or_weight=60)
            dpg.add_table_column(label=f"{s1.name} Move")
            dpg.add_table_column(label=f"{s2.name} Move")
            
            for r in range(res.rounds):
                with dpg.table_row():
                    dpg.add_text(str(r + 1))
                    act1 = res.actual_history1[r]
                    act2 = res.actual_history2[r]
                    dpg.add_text(act1, color=(16, 185, 129, 255) if act1 == "Cooperate" else (239, 68, 68, 255))
                    dpg.add_text(act2, color=(16, 185, 129, 255) if act2 == "Cooperate" else (239, 68, 68, 255))

    def start_human_ai_cb(self):
        ai_name = dpg.get_value("human_ai_combo")
        if ai_name == "Mystery AI (Random Opponent)":
            self.active_ai_strat = random.choice(self.strategies)
            self.is_mystery_ai = True
        else:
            self.active_ai_strat = next((s for s in self.strategies if s.name == ai_name), self.strategies[2])
            self.is_mystery_ai = False
            
        self.active_ai_strat.reset()
        
        self.human_score = 0.0
        self.ai_score = 0.0
        self.human_history = []
        self.ai_history = []
        self.human_round = 1
        
        dpg.set_value("human_score_text", "Your Score: 0.0")
        if self.is_mystery_ai:
            dpg.set_value("ai_score_text", "AI (Mystery Opponent) Score: 0.0")
            dpg.set_value("ai_desc_text", "Opponent Behavior: Mystery AI! Watch their moves and try to deduce their strategy.")
            dpg.set_value("status_text", "Human vs AI Game Started against a Mystery Opponent.")
        else:
            dpg.set_value("ai_score_text", f"AI ({self.active_ai_strat.name}) Score: 0.0")
            dpg.set_value("ai_desc_text", f"Opponent Behavior: {self.active_ai_strat.description}")
            dpg.set_value("status_text", f"Human vs AI Game Started against {self.active_ai_strat.name}.")
        
        dpg.delete_item("human_log_container", children_only=True)

    def reveal_mystery_ai_cb(self):
        if self.is_mystery_ai:
            dpg.set_value("ai_score_text", f"AI ({self.active_ai_strat.name}) Score: {self.ai_score:,.1f}")
            dpg.set_value("ai_desc_text", f"Revealed: {self.active_ai_strat.name} - {self.active_ai_strat.description}")
            dpg.set_value("status_text", f"Mystery AI revealed as {self.active_ai_strat.name}.")

    def human_move_cb(self, sender, app_data, user_data):
        move = user_data
        ai_move = self.active_ai_strat.play(self.ai_history, self.human_history, self.game)
        
        act_my, act_ai, s_my, s_ai = self.game.play_round(move, ai_move, noise=0.0)
        
        self.human_history.append(act_my)
        self.ai_history.append(act_ai)
        self.human_score += s_my
        self.ai_score += s_ai
        
        dpg.set_value("human_score_text", f"Your Score: {self.human_score:,.1f}")
        if self.is_mystery_ai:
            dpg.set_value("ai_score_text", f"AI (Mystery Opponent) Score: {self.ai_score:,.1f}")
        else:
            dpg.set_value("ai_score_text", f"AI ({self.active_ai_strat.name}) Score: {self.ai_score:,.1f}")
        self.human_round += 1
        dpg.set_value("human_round_text", f"Round: {self.human_round}")
        
        with dpg.group(parent="human_log_container"):
            c_my = (16, 185, 129, 255) if act_my == "Cooperate" else (239, 68, 68, 255)
            c_ai = (16, 185, 129, 255) if act_ai == "Cooperate" else (239, 68, 68, 255)
            dpg.add_text(f"Round {self.human_round-1}: You played {act_my} (+{s_my}) | AI played {act_ai} (+{s_ai})", color=c_my if act_my == "Cooperate" else c_ai)

    def build_gui(self):
        dpg.create_context()
        self.setup_theme()
        
        with dpg.window(tag="main_window", label="Game Theory Simulator", no_close=True, no_collapse=True):
            
            with dpg.group(horizontal=True):
                dpg.add_text("GAME THEORY SIMULATOR", color=(129, 140, 248, 255))
                dpg.add_spacer(width=30)
                dpg.add_text("Select Game:")
                dpg.add_combo(
                    items=["Prisoner's Dilemma", "Chicken", "Stag Hunt"],
                    default_value="Prisoner's Dilemma",
                    width=220,
                    callback=self.on_game_change
                )
                dpg.add_spacer(width=30)
                dpg.add_button(label="Export CSV & HTML Reports", callback=self.export_reports_cb)

            dpg.add_separator()
            
            with dpg.tab_bar(tag="main_tab_bar"):
                
                with dpg.tab(label="Tournament"):
                    with dpg.group(horizontal=True):
                        with dpg.child_window(width=320, height=-1):
                            dpg.add_text("Parameters", color=(245, 158, 11, 255))
                            dpg.add_separator()
                            dpg.add_slider_int(label="Rounds", tag="tourney_rounds", default_value=150, min_value=50, max_value=500, width=150)
                            dpg.add_slider_int(label="Repetitions", tag="tourney_reps", default_value=5, min_value=1, max_value=20, width=150)
                            dpg.add_slider_float(label="Noise %", tag="tourney_noise", default_value=0.0, min_value=0.0, max_value=50.0, width=150)
                            dpg.add_spacer(height=15)
                            
                            btn = dpg.add_button(label="RUN TOURNAMENT", width=-1, height=45, callback=self.run_tournament_cb)
                            dpg.bind_item_theme(btn, self.green_btn_theme)
                            
                            dpg.add_spacer(height=20)
                            dpg.add_text("Description:", color=(148, 163, 184, 255))
                            dpg.add_text("Every strategy plays against every other strategy in a round-robin arena.", wrap=300)
                            
                        with dpg.child_window(width=-1, height=-1):
                            dpg.add_text("Tournament Leaderboard")
                            dpg.add_group(tag="tourney_lb_container")
                            dpg.add_spacer(height=15)
                            dpg.add_text("Head-to-Head Payoff Matrix")
                            dpg.add_group(tag="tourney_matrix_container")

                with dpg.tab(label="Evolution"):
                    with dpg.group(horizontal=True):
                        with dpg.child_window(width=320, height=-1):
                            dpg.add_text("Parameters", color=(16, 185, 129, 255))
                            dpg.add_separator()
                            dpg.add_slider_int(label="Rounds/Match", tag="eco_rounds", default_value=100, min_value=50, max_value=300, width=150)
                            dpg.add_slider_int(label="Init Pop/Strat", tag="eco_init_pop", default_value=10, min_value=5, max_value=50, width=150)
                            dpg.add_slider_int(label="Target Gens", tag="eco_gen_target", default_value=50, min_value=10, max_value=200, width=150)
                            dpg.add_slider_float(label="Noise %", tag="eco_noise", default_value=0.0, min_value=0.0, max_value=50.0, width=150)
                            dpg.add_spacer(height=15)
                            
                            btn_full = dpg.add_button(label="RUN FULL EVOLUTION", width=-1, height=40, callback=self.run_full_evolution_cb)
                            dpg.bind_item_theme(btn_full, self.green_btn_theme)
                            dpg.add_spacer(height=8)
                            dpg.add_button(label="STEP 1 GENERATION", width=-1, height=35, callback=lambda: self.step_evolution_cb(1))
                            dpg.add_spacer(height=8)
                            dpg.add_button(label="STEP 5 GENERATIONS", width=-1, height=35, callback=lambda: self.step_evolution_cb(5))
                            dpg.add_spacer(height=8)
                            dpg.add_button(label="RESET POPULATION", width=-1, height=35, callback=self.reset_evolution_cb)
                            
                        with dpg.child_window(width=-1, height=-1):
                            dpg.add_group(tag="eco_plot_container")
                            dpg.add_spacer(height=15)
                            dpg.add_text("Population Survival")
                            dpg.add_group(tag="eco_table_container")

                with dpg.tab(label="Head-to-Head"):
                    with dpg.group(horizontal=True):
                        with dpg.child_window(width=320, height=-1):
                            dpg.add_text("Select Strategies", color=(245, 158, 11, 255))
                            dpg.add_separator()
                            strat_names = [s.name for s in self.strategies]
                            dpg.add_text("Player 1 Strategy:")
                            dpg.add_combo(items=strat_names, default_value=strat_names[2], tag="h2h_s1_combo", width=-1)
                            dpg.add_spacer(height=10)
                            dpg.add_text("Player 2 Strategy:")
                            dpg.add_combo(items=strat_names, default_value=strat_names[6], tag="h2h_s2_combo", width=-1)
                            dpg.add_spacer(height=15)
                            dpg.add_slider_int(label="Rounds", tag="h2h_rounds", default_value=100, min_value=10, max_value=500, width=150)
                            dpg.add_slider_float(label="Noise %", tag="h2h_noise", default_value=0.0, min_value=0.0, max_value=50.0, width=150)
                            dpg.add_spacer(height=15)
                            
                            btn_h2h = dpg.add_button(label="FIGHT MATCH", width=-1, height=45, callback=self.run_h2h_cb)
                            dpg.bind_item_theme(btn_h2h, self.red_btn_theme)
                            
                        with dpg.child_window(width=-1, height=-1):
                            dpg.add_text("Match Summary:")
                            dpg.add_group(tag="h2h_summary_container")
                            dpg.add_spacer(height=15)
                            dpg.add_text("Move History:")
                            dpg.add_group(tag="h2h_log_container")

                with dpg.tab(label="Human vs AI"):
                    with dpg.group(horizontal=True):
                        with dpg.child_window(width=320, height=-1):
                            dpg.add_text("Select Opponent", color=(129, 140, 248, 255))
                            dpg.add_separator()
                            strat_names = [s.name for s in self.strategies]
                            combo_items = ["Mystery AI (Random Opponent)"] + strat_names
                            dpg.add_combo(items=combo_items, default_value="Mystery AI (Random Opponent)", tag="human_ai_combo", width=-1)
                            dpg.add_spacer(height=15)
                            dpg.add_button(label="START NEW GAME", width=-1, height=40, callback=self.start_human_ai_cb)
                            dpg.add_spacer(height=8)
                            dpg.add_button(label="REVEAL MYSTERY OPPONENT", width=-1, height=35, callback=self.reveal_mystery_ai_cb)
                            dpg.add_spacer(height=20)
                            dpg.add_text("Strategy Info:", color=(148, 163, 184, 255))
                            dpg.add_text("Select an opponent and start a new game.", tag="ai_desc_text", wrap=300)
                            
                        with dpg.child_window(width=-1, height=-1):
                            with dpg.group(horizontal=True):
                                dpg.add_text("Round: 1", tag="human_round_text", color=(245, 158, 11, 255))
                                dpg.add_spacer(width=40)
                                dpg.add_text("Your Score: 0.0", tag="human_score_text", color=(16, 185, 129, 255))
                                dpg.add_spacer(width=40)
                                dpg.add_text("AI Score: 0.0", tag="ai_score_text", color=(239, 68, 68, 255))
                                
                            dpg.add_separator()
                            dpg.add_spacer(height=15)
                            
                            dpg.add_text("Make Your Move:", color=(241, 245, 249, 255))
                            with dpg.group(horizontal=True):
                                btn_c = dpg.add_button(label="COOPERATE", width=280, height=60, callback=self.human_move_cb, user_data="Cooperate")
                                dpg.bind_item_theme(btn_c, self.green_btn_theme)
                                dpg.add_spacer(width=20)
                                btn_d = dpg.add_button(label="DEFECT", width=280, height=60, callback=self.human_move_cb, user_data="Defect")
                                dpg.bind_item_theme(btn_d, self.red_btn_theme)
                                
                            dpg.add_spacer(height=20)
                            dpg.add_text("Game Log / History:")
                            with dpg.child_window(width=-1, height=-1, tag="human_log_container"):
                                dpg.add_text("Game started. Make your first move above.")

            dpg.add_separator()
            dpg.add_text("Status: Ready. Select a tab and run a simulation.", tag="status_text", color=(148, 163, 184, 255))

        dpg.create_viewport(title="Game Theory Simulator", width=1400, height=900, min_width=1000, min_height=700)
        dpg.setup_dearpygui()
        dpg.show_viewport()
        dpg.set_primary_window("main_window", True)
        
        self.reset_evolution_cb()
        self.start_human_ai_cb()
        
        dpg.start_dearpygui()
        dpg.destroy_context()

def launch_gui():
    app = GameTheoryGUI()
    app.build_gui()

if __name__ == "__main__":
    launch_gui()
