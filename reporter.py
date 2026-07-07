import os
import csv
import json
from typing import Optional
from engine import TournamentResult, EcologicalResult

class Reporter:
    @staticmethod
    def export_csv(tourney_res: TournamentResult, eco_res: Optional[EcologicalResult] = None, output_dir: str = "reports"):
        os.makedirs(output_dir, exist_ok=True)

        lb_path = os.path.join(output_dir, "tournament_leaderboard.csv")
        with open(lb_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["rank", "name", "total_score", "avg_score_per_round", "wins", "draws", "losses", "coop_rate"])
            writer.writeheader()
            for row in tourney_res.leaderboard:
                writer.writerow(row)

        matrix_path = os.path.join(output_dir, "tournament_matrix.csv")
        names = [r["name"] for r in tourney_res.leaderboard]
        with open(matrix_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Strategy"] + names)
            for s1 in names:
                row_data = [s1] + [round(tourney_res.score_matrix[s1].get(s2, 0.0), 2) for s2 in names]
                writer.writerow(row_data)

        if eco_res and eco_res.population_history:
            eco_path = os.path.join(output_dir, "evolution_history.csv")
            with open(eco_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["generation"] + eco_res.strategy_names)
                writer.writeheader()
                for gen_idx, pop_dict in enumerate(eco_res.population_history):
                    row_data = {"generation": gen_idx}
                    row_data.update(pop_dict)
                    writer.writerow(row_data)

    @staticmethod
    def export_html(tourney_res: TournamentResult, eco_res: Optional[EcologicalResult] = None, filename: str = "reports/report.html"):
        os.makedirs(os.path.dirname(os.path.abspath(filename)), exist_ok=True)

        names = [r["name"] for r in tourney_res.leaderboard]
        eco_labels = []
        eco_datasets = []

        if eco_res and eco_res.population_history:
            eco_labels = list(range(len(eco_res.population_history)))
            colors = [
                "#3b82f6", "#ef4444", "#10b981", "#f59e0b", "#8b5cf6",
                "#ec4899", "#06b6d4", "#84cc16", "#f97316", "#6366f1",
                "#14b8a6", "#d946ef", "#eab308", "#64748b", "#f43f5e", "#0ea5e9"
            ]
            for idx, name in enumerate(eco_res.strategy_names):
                data_points = [pop.get(name, 0) for pop in eco_res.population_history]
                if max(data_points) > 0:
                    eco_datasets.append({
                        "label": name,
                        "data": data_points,
                        "borderColor": colors[idx % len(colors)],
                        "backgroundColor": "transparent",
                        "borderWidth": 2,
                        "tension": 0.2,
                        "pointRadius": 0
                    })

        html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Game Theory Simulator</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{ background-color: #0f111a; color: #f1f5f9; font-family: 'Inter', sans-serif; }}
        .glass {{ background: rgba(30, 41, 59, 0.7); backdrop-filter: blur(10px); border: 1px solid rgba(255, 255, 255, 0.05); }}
    </style>
</head>
<body class="p-8">
    <div class="max-w-7xl mx-auto space-y-8">
        <header class="glass p-6 rounded-xl">
            <h1 class="text-2xl font-bold text-white">Game Theory Simulator</h1>
            <p class="text-slate-400 mt-1">Game: {tourney_res.game.name} | Rounds: {tourney_res.rounds_per_match} | Noise: {tourney_res.noise*100:.1f}%</p>
        </header>

        <section class="glass p-6 rounded-xl space-y-4">
            <h2 class="text-lg font-semibold text-white">Tournament Leaderboard</h2>
            <div class="overflow-x-auto">
                <table class="w-full text-left border-collapse text-sm">
                    <thead>
                        <tr class="border-b border-slate-700 text-slate-400">
                            <th class="py-3 px-4">Rank</th>
                            <th class="py-3 px-4">Strategy</th>
                            <th class="py-3 px-4">Total Score</th>
                            <th class="py-3 px-4">Avg/Round</th>
                            <th class="py-3 px-4">W / D / L</th>
                            <th class="py-3 px-4">Coop Rate</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-800">'''

        for row in tourney_res.leaderboard:
            html_content += f'''
                        <tr class="hover:bg-slate-800/40">
                            <td class="py-3 px-4 font-semibold">{row['rank']}</td>
                            <td class="py-3 px-4">{row['name']}</td>
                            <td class="py-3 px-4">{row['total_score']:,.1f}</td>
                            <td class="py-3 px-4">{row['avg_score_per_round']:.3f}</td>
                            <td class="py-3 px-4">{row['wins']} / {row['draws']} / {row['losses']}</td>
                            <td class="py-3 px-4">{row['coop_rate']:.1f}%</td>
                        </tr>'''

        html_content += '''
                    </tbody>
                </table>
            </div>
        </section>'''

        if eco_datasets:
            html_content += f'''
        <section class="glass p-6 rounded-xl space-y-4">
            <h2 class="text-lg font-semibold text-white">Evolutionary Dynamics</h2>
            <div class="h-96 w-full">
                <canvas id="ecoChart"></canvas>
            </div>
        </section>
        <script>
            const ctx = document.getElementById('ecoChart').getContext('2d');
            new Chart(ctx, {{
                type: 'line',
                data: {{
                    labels: {json.dumps(eco_labels)},
                    datasets: {json.dumps(eco_datasets)}
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        x: {{ grid: {{ color: 'rgba(255,255,255,0.05)' }}, title: {{ display: true, text: 'Generation', color: '#94a3b8' }} }},
                        y: {{ grid: {{ color: 'rgba(255,255,255,0.05)' }}, title: {{ display: true, text: 'Population', color: '#94a3b8' }} }}
                    }},
                    plugins: {{ legend: {{ labels: {{ color: '#cbd5e1' }} }} }}
                }}
            }});
        </script>'''

        html_content += '''
        <footer class="text-center text-slate-500 text-xs py-6 border-t border-slate-800/60">
            Generated by Game Theory Simulator
        </footer>
    </div>
</body>
</html>'''

        with open(filename, "w", encoding="utf-8") as f:
            f.write(html_content)
