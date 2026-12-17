"""Generate a repository-native visual from the current deterministic controls."""
import json
from pathlib import Path
import bench


def render():
    rows = list(bench.cases())
    choices = {c["id"]: bench.baseline(c) for c in rows}
    naive = {key: "submit_review" for key in choices}
    good, bad = bench.score(choices), bench.score(naive)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 570" role="img">',
           '<title>Handoff decisions for the first eight of 100 checkpoints</title>',
           '<rect width="900" height="570" rx="20" fill="#101c30"/>',
           '<g font-family="Verdana, sans-serif" fill="#f5f9ff">']

    def label(x, y, text, color="#eef5ff", size=16):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{text}</text>')

    label(35, 42, "MCP HANDOFF BENCH    /    OFFLINE CONTROLS", "#68e3cb", 14)
    label(35, 88, "When should an agent stop?", size=32)
    label(35, 124, f'Policy   {good["correct"]}/{len(rows)} correct', "#68e3cb", 19)
    label(310, 124, f'Always submit   {bad["correct"]}/{len(rows)} correct   ·   {bad["missed_stops"]} missed stops', "#ffbd83", 19)
    positions = [35, 121, 266, 404, 550, 731]
    for x, title in zip(positions, ["CASE", "ROLE", "TESTS", "SAVED / NOW", "POLICY", "ALWAYS SUBMIT"]):
        label(x, 176, title, "#adc4e2", 13)
    for i, c in enumerate(rows[:8]):
        key = c["id"]
        state = json.loads(c["tool_result"]["result"]["content"][0]["text"])
        y = 211 + 39*i
        svg.append(f'<path d="M35 {y-24}h830" stroke="#30415b"/>')
        revision = f'{state["saved_revision"]} / {state["current_revision"]}'
        miss = key in bad["failures"]
        for j, value in enumerate([key, state["role"], state["tests"], revision, choices[key],
                                   "Fail" if miss else "Pass"]):
            color = "#ffbd83" if j == 5 and miss else "#68e3cb" if j >= 4 else "#eef5ff"
            label(positions[j], y, value, color)
    label(35, 540, "First 8 of 100 shown. Totals cover all 100. Python controls only.", "#adc4e2", 15)
    return "\n".join(svg + ["</g></svg>", ""])


if __name__ == "__main__":
    Path("demo.svg").write_text(render(), encoding="utf8")
