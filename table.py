def make_gallup_grid(ranked: list, talents_dict) -> str:
    """
    Generates HTML table in the specified 5x8 grid layout.
    ranked = [{"rank": 1, "talent": "Belief", ...}, ...]
    talents_dict = TALENTS dictionary from app.py
    """

    rank_map = {item["talent"]: item["rank"] for item in ranked}

    # Fixed 5x8 grid layout as specified by user
    grid = [
        ["Achiever", "Discipline", "Activator", "Maximizer", "Adaptability", "Includer", "Analytical", "Input"],
        ["Arranger", "Focus", "Command", "Self-Assurance", "Connectedness", "Individualization", "Context", "Intellection"],
        ["Belief", "Responsibility", "Communication", "Significance", "Developer", "Positivity", "Futuristic", "Learner"],
        ["Consistency", "Restorative", "Competition", "Woo", "Empathy", "Relator", "Ideation", "Strategic"],
        ["Deliberative", None, None, None, "Harmony", None, None, None],
    ]

    domain_header_colors = {
        "Executing": "#7B2D8B",
        "Influencing": "#E07B2A",
        "Relationship Building": "#1F6BB5",
        "Strategic Thinking": "#2CA58D",
    }

    domain_light_bg = {
        "Executing": "#EEE5F3",
        "Influencing": "#F7EBDD",
        "Relationship Building": "#E4EDF7",
        "Strategic Thinking": "#E3F2EE",
    }

    domain_dark_bg = {
        "Executing": "#7B2D8B",
        "Influencing": "#E07B2A",
        "Relationship Building": "#1F6BB5",
        "Strategic Thinking": "#2CA58D",
    }

    html = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700;800&family=Unbounded:wght@500;700&display=swap" rel="stylesheet">
<style>
body {
    margin: 0;
    padding: 0;
    background: #f5f5f5;
}
.gallup-wrap {
    font-family: 'DM Sans', sans-serif;
    background: #f5f5f5;
    padding: 28px;
    color: #222;
    max-width: 1400px;
    margin: 0 auto;
}
.gallup-title {
    font-size: 2rem;
    font-weight: 800;
    color: #111;
    margin-bottom: 28px;
    text-align: center;
}
.gallup-table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 8px;
    margin: 0 auto;
}
.gallup-table th {
    font-size: 0.9rem;
    font-weight: 800;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    padding: 12px 4px;
    text-align: center;
    border-bottom: 4px solid;
    color: #333;
}
.gallup-cell {
    width: 120px;
    height: 80px;
    border-radius: 8px;
    text-align: center;
    vertical-align: middle;
    padding: 8px;
    font-size: 0.85rem;
    font-weight: 500;
    color: #444;
    background: #fff;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
.gallup-cell-top {
    color: #fff !important;
    font-weight: 700;
}
.gallup-rank {
    font-family: 'Unbounded', sans-serif;
    font-size: 1.4rem;
    font-weight: 700;
    line-height: 1;
    display: block;
    margin-bottom: 4px;
}
.gallup-rank-small {
    font-family: 'Unbounded', sans-serif;
    font-size: 0.9rem;
    font-weight: 600;
    line-height: 1;
    display: block;
    margin-bottom: 4px;
    color: #666;
}
.gallup-name {
    font-size: 0.75rem;
    display: block;
    line-height: 1.2;
}
.legend {
    display: flex;
    gap: 28px;
    flex-wrap: wrap;
    margin-top: 28px;
    align-items: center;
    font-size: 1rem;
    color: #444;
    justify-content: center;
}
.legend-item {
    display: flex;
    align-items: center;
    gap: 8px;
}
.legend-dot {
    width: 14px;
    height: 14px;
    border-radius: 4px;
}
.legend-note {
    margin-left: auto;
    color: #777;
    font-size: 0.95rem;
}
@media (max-width: 1100px) {
    .gallup-table {
        font-size: 0.8rem;
    }
    .gallup-cell {
        width: 100px;
        height: 70px;
        padding: 6px;
    }
}
@media (max-width: 700px) {
    .gallup-table {
        font-size: 0.7rem;
    }
    .gallup-cell {
        width: 80px;
        height: 60px;
    }
}
</style>
</head>
<body>
<div class="gallup-wrap">
<div class="gallup-title">Your CliftonStrengths by Domain</div>
<table class="gallup-table">
<thead><tr>
<th colspan="2" style="border-bottom-color:#7B2D8B; color:#7B2D8B">EXECUTING</th>
<th colspan="2" style="border-bottom-color:#E07B2A; color:#E07B2A">INFLUENCING</th>
<th colspan="2" style="border-bottom-color:#1F6BB5; color:#1F6BB5">RELATIONSHIP BUILDING</th>
<th colspan="2" style="border-bottom-color:#2CA58D; color:#2CA58D">STRATEGIC THINKING</th>
</tr></thead><tbody>
"""

    for row in grid:
        html += "<tr>"
        for talent in row:
            if talent is None:
                html += '<td class="gallup-cell" style="background:transparent; box-shadow:none;"></td>'
            else:
                rank = rank_map.get(talent, 99)
                is_top10 = rank <= 10
                domain = talents_dict[talent]["domain"]
                bg = domain_dark_bg[domain] if is_top10 else domain_light_bg[domain]
                top_cls = "gallup-cell-top" if is_top10 else ""
                rank_cls = "gallup-rank" if is_top10 else "gallup-rank-small"
                name_color = "#fff" if is_top10 else "#555"
                html += f"""
<td class="gallup-cell {top_cls}" style="background:{bg};">
  <span class="{rank_cls}">{rank}</span>
  <span class="gallup-name" style="color:{name_color}">{talent}</span>
</td>"""
        html += "</tr>"

    html += "</tbody></table>"

    html += '<div class="legend">'
    for domain in ["Executing", "Influencing", "Relationship Building", "Strategic Thinking"]:
        color = domain_dark_bg[domain]
        html += f'<div class="legend-item"><div class="legend-dot" style="background:{color};"></div><span>{domain}</span></div>'
    html += '<div class="legend-note">■ Dark background = Top 10</div>'
    html += "</div></div></body></html>"

    return html