"""
build_map.py - the first interactive feature: a choropleth of federal contract
awards by state, rendered to a standalone, hover-interactive HTML file.

Produces two views from the processed CSVs:
  1. All FY24 contract dollars by state (place of performance)
  2. Riomare-sector (construction + IT) share of each state's contract total

Output: outputs/contract_map.html  (open in any browser; no server needed)
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

BASE = Path(__file__).resolve().parent.parent
PROC = BASE / "data" / "processed"
OUT = BASE / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

# Retro-terminal palette to match the interactive-resume style guide.
BG = "#000000"
GREEN = "#22c55e"
TEXT = "#e0e0e0"
MUTED = "#888888"


def _us_states(df: pd.DataFrame) -> pd.DataFrame:
    """Keep only the 50 states + DC (2-letter codes Plotly can map)."""
    return df[df["state"].str.len() == 2].copy()


def build() -> Path:
    states = _us_states(pd.read_csv(PROC / "by_state.csv"))
    share = _us_states(pd.read_csv(PROC / "riomare_share_by_state.csv"))

    states["amount_b"] = states["amount"] / 1e9
    share["share_pct"] = share["riomare_share"] * 100

    trace_total = go.Choropleth(
        locations=states["state"],
        z=states["amount_b"],
        locationmode="USA-states",
        colorscale=[[0, "#03160b"], [0.5, "#15803d"], [1, GREEN]],
        marker_line_color="#1e1e1e",
        colorbar_title="$B",
        customdata=states[["display_name", "per_capita"]],
        hovertemplate="<b>%{customdata[0]}</b><br>"
        "Contract $: $%{z:.1f}B<br>"
        "Per capita: $%{customdata[1]:,.0f}<extra></extra>",
        visible=True,
    )
    trace_share = go.Choropleth(
        locations=share["state"],
        z=share["share_pct"],
        locationmode="USA-states",
        colorscale=[[0, "#03160b"], [0.5, "#0d9488"], [1, "#2dd4bf"]],
        marker_line_color="#1e1e1e",
        colorbar_title="%",
        customdata=share[["display_name", "riomare_amount"]],
        hovertemplate="<b>%{customdata[0]}</b><br>"
        "Riomare-sector share: %{z:.1f}%<br>"
        "Sector $: $%{customdata[1]:,.0f}<extra></extra>",
        visible=False,
    )

    fig = go.Figure(data=[trace_total, trace_share])
    fig.update_layout(
        title=dict(
            text="> FEDERAL CONTRACT AWARDS BY STATE &nbsp;|&nbsp; FY2024",
            font=dict(color=GREEN, size=20, family="Fira Code, monospace"),
            x=0.5,
        ),
        paper_bgcolor=BG,
        geo=dict(bgcolor=BG, scope="usa", lakecolor=BG,
                 landcolor="#0a0a0a", subunitcolor="#1e1e1e"),
        font=dict(color=TEXT, family="Fira Code, monospace"),
        margin=dict(l=10, r=10, t=70, b=60),
        updatemenus=[dict(
            type="buttons", direction="right", x=0.5, xanchor="center", y=-0.04,
            bgcolor="#111111", bordercolor="#1e1e1e", font=dict(color=TEXT),
            buttons=[
                dict(label="Total contract $", method="update",
                     args=[{"visible": [True, False]}]),
                dict(label="Riomare-sector share", method="update",
                     args=[{"visible": [False, True]}]),
            ],
        )],
        annotations=[dict(
            text="Source: USAspending.gov API (FY2024 contract awards, place of performance)",
            showarrow=False, x=0.5, y=-0.12, xref="paper", yref="paper",
            font=dict(color=MUTED, size=10),
        )],
    )

    out = OUT / "contract_map.html"
    fig.write_html(out, include_plotlyjs="cdn")
    return out


if __name__ == "__main__":
    path = build()
    print(f"Interactive map written to {path.relative_to(BASE)}")
    print("Open it in a browser - hover states, toggle the two views.")
