"""
app.py
======
Plotly Dash dashboard for the EduWaste and Retention Diagnostic project.
10Alytics Global Hackathon 2026 — Track 3: Education (SDG 12).

Three pages (sidebar navigation):
    Page 1 — Global Overview
        Choropleth world map (out-of-school headcount by country)
        Regional bar chart + focus-region trend line
        KPI strip (global totals)

    Page 2 — Retention & Gender Gap
        Boxplot: primary-to-secondary drop-off by income group
        Horizontal bar: top-20 secondary gender enrollment gap

    Page 3 — Spending vs. Learning
        Scatter: LAYS vs. education expenditure (% of GDP)
        Data table: high-spend / low-LAYS quadrant countries

Usage
-----
    pip install -r requirements.txt
    python app/app.py          # development server on http://127.0.0.1:8050

Deployment (Render)
-------------------
    Push repository to GitHub. Connect the repo in Render.
    Build command : pip install -r requirements.txt
    Start command : gunicorn app.app:server
"""

import os

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dash_table, dcc, html

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROCESSED = os.path.join(ROOT, "data", "processed")

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

latest = pd.read_csv(os.path.join(PROCESSED, "fact_edu_latest.csv"))
yearly = pd.read_csv(os.path.join(PROCESSED, "fact_edu_yearly.csv"))

# ---------------------------------------------------------------------------
# Design tokens (must stay in sync with style.css custom properties)
# ---------------------------------------------------------------------------

BG           = "#090c12"
SIDEBAR_BG   = "#0d1018"
SURFACE      = "#111520"
SURFACE_2    = "#181d2e"
BORDER       = "rgba(255,255,255,0.07)"
TEXT         = "#dde1ec"
TEXT_MUTED   = "#7c8498"
TEXT_DIM     = "#4a5168"
ACCENT       = "#e05252"
ACCENT_BLUE  = "#4fa8e8"
ACCENT_AMBER = "#f0a940"
ACCENT_GREEN = "#34c97a"

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

INCOME_ORDER = [
    "Low income",
    "Lower middle income",
    "Upper middle income",
    "High income",
]

INCOME_COLORS = {
    "Low income":          "#e05252",
    "Lower middle income": "#f0a940",
    "Upper middle income": "#4fa8e8",
    "High income":         "#34c97a",
}

REGION_OPTIONS = [{"label": "All regions", "value": "ALL"}] + [
    {"label": r, "value": r}
    for r in sorted(latest["region"].dropna().unique())
]

INCOME_OPTIONS = [{"label": "All income groups", "value": "ALL"}] + [
    {"label": g, "value": g} for g in INCOME_ORDER
]

SOURCE_UNESCO = (
    "Source: Our World in Data / UNESCO via 10Alytics Education Track Dataset"
)
SOURCE_WB = (
    "Source: Our World in Data / UNESCO and World Bank Open Data "
    "via 10Alytics Education Track Dataset"
)

PLOT_CONFIG = {"displayModeBar": False, "responsive": True}

FOCUS_REGIONS = ["Sub-Saharan Africa", "South Asia"]

LIBYA_NOTE = "Libya: UNESCO enrolment data from 1980 — not suitable for policy comparison"

# ---------------------------------------------------------------------------
# Shared Plotly layout base — dark theme
# ---------------------------------------------------------------------------

def _base_layout(**overrides) -> dict:
    base = dict(
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        font=dict(
            family="-apple-system,'Segoe UI',system-ui,sans-serif",
            color=TEXT,
            size=12,
        ),
        margin=dict(l=14, r=14, t=14, b=14),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            bordercolor=BORDER,
            borderwidth=1,
            font=dict(size=11, color=TEXT_MUTED),
        ),
        xaxis=dict(
            gridcolor=BORDER,
            linecolor="rgba(0,0,0,0)",
            tickcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_MUTED, size=11),
            title_font=dict(color=TEXT_MUTED, size=11),
            zeroline=False,
        ),
        yaxis=dict(
            gridcolor=BORDER,
            linecolor="rgba(0,0,0,0)",
            tickcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_MUTED, size=11),
            title_font=dict(color=TEXT_MUTED, size=11),
            zeroline=False,
        ),
    )
    base.update(overrides)
    return base


# ---------------------------------------------------------------------------
# KPI helpers
# ---------------------------------------------------------------------------

def _fmt_millions(value: float) -> str:
    return f"{value / 1e6:.1f}M"


def _global_kpis(df: pd.DataFrame) -> dict:
    oos = df.dropna(subset=["out_of_school_total"])
    total = oos["out_of_school_total"].sum()
    focus = oos[oos["region"].isin(FOCUS_REGIONS)]["out_of_school_total"].sum()
    return {
        "total": total,
        "focus": focus,
        "focus_pct": focus / total * 100 if total else 0,
    }


# ---------------------------------------------------------------------------
# Chart builders — Page 1: Global Overview
# ---------------------------------------------------------------------------

def build_choropleth(df: pd.DataFrame) -> go.Figure:
    """Choropleth world map coloured by out-of-school headcount."""
    data = df.dropna(subset=["out_of_school_total"]).copy()
    data["oos_millions"] = data["out_of_school_total"] / 1e6
    data["hover"] = (
        "<b>" + data["country_name"] + "</b><br>"
        + "Out of school: "
        + data["oos_millions"].apply(lambda x: f"{x:.2f}M")
        + "<br>Region: " + data["region"]
        + "<br>Income group: " + data["income_group"]
        + "<br>Data year: "
        + data["out_of_school_total_year"].astype("Int64").astype(str)
    )
    fig = go.Figure(go.Choropleth(
        locations=data["iso3"],
        z=data["oos_millions"],
        customdata=data["hover"],
        hovertemplate="%{customdata}<extra></extra>",
        colorscale=[
            [0.00, "#111520"],
            [0.04, "#3b1414"],
            [0.15, "#6b1c1c"],
            [0.40, "#a82828"],
            [0.70, ACCENT],
            [1.00, "#ff8080"],
        ],
        colorbar=dict(
            title=dict(
                text="Out of school (M)",
                font=dict(color=TEXT_MUTED, size=11),
                side="right",
            ),
            thickness=10,
            len=0.50,
            x=1.01,
            tickfont=dict(color=TEXT_MUTED, size=10),
            bgcolor="rgba(0,0,0,0)",
            bordercolor="rgba(0,0,0,0)",
            borderwidth=0,
            tickformat=".1f",
        ),
        marker_line_color="rgba(255,255,255,0.06)",
        marker_line_width=0.5,
        zmin=0,
    ))
    fig.update_geos(
        showframe=False,
        showcoastlines=False,
        showland=True,
        landcolor="#16192a",
        showocean=True,
        oceancolor="#090c12",
        showlakes=False,
        showcountries=True,
        countrycolor="rgba(255,255,255,0.07)",
        projection_type="natural earth",
        bgcolor="#090c12",
        lataxis_range=[-60, 85],
    )
    fig.update_layout(
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        margin=dict(l=0, r=0, t=4, b=4),
        height=400,
        font=dict(color=TEXT, size=11),
        geo=dict(bgcolor=SURFACE),
    )
    return fig


def build_region_bar(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart of out-of-school totals by region."""
    data = (
        df.dropna(subset=["out_of_school_total"])
        .groupby("region")["out_of_school_total"]
        .sum()
        .sort_values(ascending=True)
        .reset_index()
    )
    data["millions"] = data["out_of_school_total"] / 1e6

    colors = [
        ACCENT if r in FOCUS_REGIONS else TEXT_DIM
        for r in data["region"]
    ]
    text_labels = [f"{v:.1f}M" for v in data["millions"]]

    fig = go.Figure(go.Bar(
        x=data["millions"],
        y=data["region"],
        orientation="h",
        marker=dict(
            color=colors,
            line_width=0,
            cornerradius=5,
        ),
        text=text_labels,
        textposition="outside",
        textfont=dict(color=TEXT_MUTED, size=11),
        cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>%{x:.1f}M out of school<extra></extra>",
    ))
    fig.update_layout(**_base_layout(
        height=320,
        margin=dict(l=14, r=72, t=14, b=40),
        xaxis=dict(
            title="Children out of school (millions)",
            gridcolor=BORDER,
            tickfont=dict(color=TEXT_MUTED, size=11),
            title_font=dict(color=TEXT_MUTED, size=11),
            zeroline=False,
            linecolor="rgba(0,0,0,0)",
            tickcolor="rgba(0,0,0,0)",
            range=[0, data["millions"].max() * 1.18],
        ),
        yaxis=dict(
            tickfont=dict(color=TEXT_MUTED, size=11),
            gridcolor="rgba(0,0,0,0)",
            linecolor="rgba(0,0,0,0)",
            tickcolor="rgba(0,0,0,0)",
            zeroline=False,
        ),
        showlegend=False,
        bargap=0.35,
    ))
    return fig


def build_oos_trend(yearly_df: pd.DataFrame) -> go.Figure:
    """Line chart of out-of-school trend for Sub-Saharan Africa and South Asia."""
    data = (
        yearly_df[
            yearly_df["region"].isin(FOCUS_REGIONS) & (yearly_df["year"] >= 2000)
        ]
        .dropna(subset=["out_of_school_total"])
        .groupby(["year", "region"])["out_of_school_total"]
        .sum()
        .reset_index()
    )
    data["millions"] = data["out_of_school_total"] / 1e6

    region_styles = {
        "Sub-Saharan Africa": ACCENT,
        "South Asia": ACCENT_BLUE,
    }

    fig = go.Figure()
    for region, color in region_styles.items():
        subset = data[data["region"] == region]
        if subset.empty:
            continue
        fig.add_trace(go.Scatter(
            x=subset["year"],
            y=subset["millions"],
            mode="lines+markers",
            name=region,
            line=dict(color=color, width=2),
            marker=dict(size=4, color=color),
            hovertemplate=(
                f"<b>{region}</b><br>Year: %{{x}}<br>"
                "Out of school: %{y:.1f}M<extra></extra>"
            ),
        ))

    fig.update_layout(**_base_layout(
        height=320,
        margin=dict(l=14, r=14, t=14, b=40),
        xaxis=dict(
            title="Year",
            gridcolor=BORDER,
            tickfont=dict(color=TEXT_MUTED, size=11),
            title_font=dict(color=TEXT_MUTED, size=11),
            zeroline=False,
            linecolor="rgba(0,0,0,0)",
            tickcolor="rgba(0,0,0,0)",
        ),
        yaxis=dict(
            title="Out of school (millions)",
            gridcolor=BORDER,
            tickfont=dict(color=TEXT_MUTED, size=11),
            title_font=dict(color=TEXT_MUTED, size=11),
            zeroline=False,
            linecolor="rgba(0,0,0,0)",
            tickcolor="rgba(0,0,0,0)",
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11, color=TEXT_MUTED),
            x=0.98,
            xanchor="right",
            y=0.98,
        ),
    ))
    return fig


# ---------------------------------------------------------------------------
# Chart builders — Page 2: Retention & Gender Gap
# ---------------------------------------------------------------------------

def build_retention_boxplot(df: pd.DataFrame) -> go.Figure:
    """Boxplot of primary-to-secondary drop-off by income group."""
    data = df.dropna(subset=["primary_to_secondary_drop_pp"])

    fig = go.Figure()
    for group in INCOME_ORDER:
        subset = data[data["income_group"] == group]["primary_to_secondary_drop_pp"]
        if subset.empty:
            continue
        color = INCOME_COLORS[group]
        r = int(color[1:3], 16)
        g_ch = int(color[3:5], 16)
        b = int(color[5:7], 16)
        fill = f"rgba({r},{g_ch},{b},0.18)"
        fig.add_trace(go.Box(
            y=subset,
            name=group,
            marker_color=color,
            line=dict(color=color, width=1.5),
            fillcolor=fill,
            opacity=1,
            boxmean=False,
            hovertemplate="<b>" + group + "</b><br>%{y:.1f} pp<extra></extra>",
        ))

    fig.add_hline(
        y=0,
        line_dash="dot",
        line_color="rgba(255,255,255,0.15)",
        line_width=1,
    )
    fig.update_layout(**_base_layout(
        height=400,
        margin=dict(l=14, r=14, t=14, b=48),
        yaxis=dict(
            title="Percentage points",
            gridcolor=BORDER,
            tickfont=dict(color=TEXT_MUTED, size=11),
            title_font=dict(color=TEXT_MUTED, size=11),
            zeroline=False,
            linecolor="rgba(0,0,0,0)",
            tickcolor="rgba(0,0,0,0)",
        ),
        xaxis=dict(
            tickfont=dict(color=TEXT_MUTED, size=11),
            gridcolor="rgba(0,0,0,0)",
            linecolor="rgba(0,0,0,0)",
            tickcolor="rgba(0,0,0,0)",
            zeroline=False,
        ),
        showlegend=False,
    ))
    return fig


def build_gender_gap_bar(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart of the top-20 secondary gender enrollment gaps."""
    data = (
        df.dropna(subset=["secondary_gender_gap_pp"])
        .assign(abs_gap=lambda d: d["secondary_gender_gap_pp"].abs())
        .sort_values("abs_gap", ascending=False)
        .head(20)
        .sort_values("secondary_gender_gap_pp")
    )

    colors = [
        ACCENT_BLUE if v >= 0 else ACCENT
        for v in data["secondary_gender_gap_pp"]
    ]

    hover_texts = []
    for _, row in data.iterrows():
        base = (
            f"<b>{row['country_name']}</b><br>"
            f"Gap: {row['secondary_gender_gap_pp']:+.1f} pp"
        )
        if row["iso3"] == "LBY":
            base += f"<br><i>{LIBYA_NOTE}</i>"
        else:
            yr = int(row["secondary_gender_gap_pp_year"]) if pd.notna(
                row["secondary_gender_gap_pp_year"]
            ) else "n/a"
            base += f"<br>Data year: {yr}"
        hover_texts.append(base)

    fig = go.Figure(go.Bar(
        x=data["secondary_gender_gap_pp"],
        y=data["country_name"],
        orientation="h",
        marker_color=colors,
        marker_line_width=0,
        customdata=hover_texts,
        hovertemplate="%{customdata}<extra></extra>",
    ))
    fig.add_vline(x=0, line_color="rgba(255,255,255,0.14)", line_width=1)
    fig.update_layout(**_base_layout(
        height=480,
        margin=dict(l=14, r=14, t=14, b=48),
        xaxis=dict(
            title="Male minus female secondary net enrolment rate (pp)",
            gridcolor=BORDER,
            tickfont=dict(color=TEXT_MUTED, size=11),
            title_font=dict(color=TEXT_MUTED, size=11),
            zeroline=False,
            linecolor="rgba(0,0,0,0)",
            tickcolor="rgba(0,0,0,0)",
        ),
        yaxis=dict(
            tickfont=dict(color=TEXT_MUTED, size=11),
            gridcolor="rgba(0,0,0,0)",
            linecolor="rgba(0,0,0,0)",
            tickcolor="rgba(0,0,0,0)",
            zeroline=False,
        ),
        showlegend=False,
    ))
    return fig


# ---------------------------------------------------------------------------
# Chart builders — Page 3: Spending vs. Learning
# ---------------------------------------------------------------------------

def build_lays_scatter(df: pd.DataFrame, highlight_region: str = "ALL") -> go.Figure:
    """Scatter: LAYS vs. education expenditure (% of GDP), by income group."""
    data = df.dropna(subset=["lays", "edu_exp_pct_gdp"])

    fig = go.Figure()
    for group in INCOME_ORDER:
        subset = data[data["income_group"] == group]
        if subset.empty:
            continue
        fig.add_trace(go.Scatter(
            x=subset["edu_exp_pct_gdp"],
            y=subset["lays"],
            mode="markers",
            name=group,
            marker=dict(
                color=INCOME_COLORS[group],
                size=8,
                opacity=0.80,
                line=dict(width=0.5, color="rgba(255,255,255,0.1)"),
            ),
            customdata=subset[
                ["country_name", "region", "lays_year", "edu_exp_pct_gdp_year"]
            ].values,
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Region: %{customdata[1]}<br>"
                "LAYS: %{y:.2f} (year: %{customdata[2]})<br>"
                "Spending: %{x:.2f}%% GDP (year: %{customdata[3]})"
                "<extra></extra>"
            ),
        ))

    if highlight_region == "ALL":
        annotate_df = data[data["region"].isin(FOCUS_REGIONS)]
    else:
        annotate_df = data[data["region"] == highlight_region]

    for _, row in annotate_df.iterrows():
        fig.add_annotation(
            x=row["edu_exp_pct_gdp"],
            y=row["lays"],
            text=row["iso3"],
            showarrow=False,
            font=dict(size=6.5, color=TEXT_MUTED),
            xanchor="left",
            yanchor="bottom",
        )

    med_spend = data["edu_exp_pct_gdp"].median()
    med_lays  = data["lays"].median()
    x_max     = data["edu_exp_pct_gdp"].max() * 1.05
    y_max     = data["lays"].max() * 1.04
    y_min     = data["lays"].min() * 0.96

    fig.add_vline(
        x=med_spend,
        line_dash="dot",
        line_color="rgba(255,255,255,0.11)",
        line_width=1,
    )
    fig.add_hline(
        y=med_lays,
        line_dash="dot",
        line_color="rgba(255,255,255,0.11)",
        line_width=1,
    )

    # Quadrant corner labels
    _quad_font = dict(size=9, color=TEXT_DIM)
    fig.add_annotation(
        x=x_max, y=y_max,
        text="HIGH SPEND / HIGH LAYS",
        showarrow=False, font=_quad_font,
        xanchor="right", yanchor="top",
    )
    fig.add_annotation(
        x=x_max, y=y_min,
        text="HIGH SPEND / LOW LAYS",
        showarrow=False, font=dict(size=9, color=ACCENT),
        xanchor="right", yanchor="bottom",
    )
    fig.add_annotation(
        x=data["edu_exp_pct_gdp"].min() * 0.96, y=y_max,
        text="LOW SPEND / HIGH LAYS",
        showarrow=False, font=_quad_font,
        xanchor="left", yanchor="top",
    )
    fig.add_annotation(
        x=data["edu_exp_pct_gdp"].min() * 0.96, y=y_min,
        text="LOW SPEND / LOW LAYS",
        showarrow=False, font=_quad_font,
        xanchor="left", yanchor="bottom",
    )

    fig.update_layout(**_base_layout(
        height=500,
        margin=dict(l=14, r=14, t=14, b=50),
        xaxis=dict(
            title="Government education expenditure (% of GDP)",
            gridcolor=BORDER,
            tickfont=dict(color=TEXT_MUTED, size=11),
            title_font=dict(color=TEXT_MUTED, size=11),
            zeroline=False,
            linecolor="rgba(0,0,0,0)",
            tickcolor="rgba(0,0,0,0)",
        ),
        yaxis=dict(
            title="Learning-Adjusted Years of Schooling (LAYS)",
            gridcolor=BORDER,
            tickfont=dict(color=TEXT_MUTED, size=11),
            title_font=dict(color=TEXT_MUTED, size=11),
            zeroline=False,
            linecolor="rgba(0,0,0,0)",
            tickcolor="rgba(0,0,0,0)",
        ),
        legend=dict(
            title=dict(text="Income group", font=dict(color=TEXT_DIM, size=10)),
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11, color=TEXT_MUTED),
            bordercolor=BORDER,
            borderwidth=1,
        ),
    ))
    return fig


def build_quadrant_table(df: pd.DataFrame) -> dash_table.DataTable:
    """Data table showing countries in the high-spend / low-LAYS quadrant."""
    data = df.dropna(subset=["lays", "edu_exp_pct_gdp"])
    med_spend = data["edu_exp_pct_gdp"].median()
    med_lays  = data["lays"].median()

    quadrant = (
        data[
            (data["edu_exp_pct_gdp"] > med_spend) & (data["lays"] < med_lays)
        ]
        .sort_values("lays")
        [["country_name", "region", "income_group",
          "edu_exp_pct_gdp", "lays",
          "edu_exp_pct_gdp_year", "lays_year"]]
        .rename(columns={
            "country_name":         "Country",
            "region":               "Region",
            "income_group":         "Income group",
            "edu_exp_pct_gdp":      "Spending (% GDP)",
            "lays":                 "LAYS",
            "edu_exp_pct_gdp_year": "Spend year",
            "lays_year":            "LAYS year",
        })
    )
    quadrant["Spending (% GDP)"] = quadrant["Spending (% GDP)"].round(2)
    quadrant["LAYS"] = quadrant["LAYS"].round(2)

    return dash_table.DataTable(
        data=quadrant.to_dict("records"),
        columns=[{"name": c, "id": c} for c in quadrant.columns],
        sort_action="native",
        page_size=12,
        style_table={"overflowX": "auto"},
        style_header={
            "backgroundColor": SURFACE_2,
            "color": TEXT_MUTED,
            "fontWeight": "600",
            "fontSize": "0.69rem",
            "textTransform": "uppercase",
            "letterSpacing": "0.05em",
            "padding": "9px 12px",
            "border": f"1px solid {BORDER}",
        },
        style_cell={
            "fontSize": "0.80rem",
            "padding": "8px 12px",
            "border": "1px solid rgba(255,255,255,0.04)",
            "textAlign": "left",
            "backgroundColor": SURFACE,
            "color": TEXT,
        },
        style_data_conditional=[
            {
                "if": {"row_index": "odd"},
                "backgroundColor": "rgba(255,255,255,0.025)",
            },
        ],
    )


# ---------------------------------------------------------------------------
# KPI card helper
# ---------------------------------------------------------------------------

def _kpi_card(
    value: str,
    label: str,
    sublabel: str,
    colour: str = "red",
) -> html.Div:
    """Render a single KPI card.

    Parameters
    ----------
    value:
        Formatted metric string displayed prominently.
    label:
        Short uppercase metric name shown above the value.
    sublabel:
        Descriptive line shown beneath the value.
    colour:
        CSS modifier suffix. One of ``red``, ``blue``, ``amber``, ``green``.
    """
    return html.Div([
        html.Div([
            html.Span(label, className="kpi-label"),
            html.Div(className="kpi-icon"),
        ], className="kpi-top"),
        html.Div(value, className="kpi-value"),
        html.Div(sublabel, className="kpi-sublabel"),
    ], className=f"kpi-card kpi-card--{colour}")


# ---------------------------------------------------------------------------
# Page layout builders
# ---------------------------------------------------------------------------

def _page1() -> list:
    kpis = _global_kpis(latest)
    return [
        html.Div([
            html.H2("Global Overview"),
            html.P("Out-of-school children and youth by country, region, and trend."),
        ], className="page-heading"),

        html.Div([
            _kpi_card(
                value=_fmt_millions(kpis["total"]),
                label="Out of school",
                sublabel="children and youth globally",
                colour="red",
            ),
            _kpi_card(
                value=_fmt_millions(kpis["focus"]),
                label="Focus regions",
                sublabel="Sub-Saharan Africa and South Asia",
                colour="amber",
            ),
            _kpi_card(
                value=f"{kpis['focus_pct']:.1f}%",
                label="Concentration",
                sublabel="of global total in focus regions",
                colour="blue",
            ),
            _kpi_card(
                value="180",
                label="Countries",
                sublabel="with out-of-school data",
                colour="green",
            ),
        ], className="kpi-row"),

        html.Div([
            html.Div([
                html.Div("Income group", className="control-label"),
                dcc.Dropdown(
                    id="p1-income-filter",
                    options=INCOME_OPTIONS,
                    value="ALL",
                    clearable=False,
                ),
            ], className="control-group"),
        ], className="control-row"),

        html.Div([
            html.P("Out-of-school", className="chart-label"),
            html.P("Children and youth out of school by country",
                   className="chart-title"),
            html.P("Latest available reporting year per country. "
                   "Hover a country for details.",
                   className="chart-subtitle"),
            dcc.Graph(id="p1-choropleth", config=PLOT_CONFIG),
            html.P(SOURCE_UNESCO, className="source-note"),
        ], className="chart-card-full"),

        html.Div(className="divider"),

        html.Div([
            html.Div([
                html.P("By region", className="chart-label"),
                html.P("Out-of-school headcount by region",
                       className="chart-title"),
                html.P("Sum of latest available year per country. "
                       "Focus regions highlighted.",
                       className="chart-subtitle"),
                dcc.Graph(id="p1-region-bar", config=PLOT_CONFIG),
                html.P(SOURCE_UNESCO, className="source-note"),
            ], className="chart-card"),

            html.Div([
                html.P("Trend 2000–2019", className="chart-label"),
                html.P("Sub-Saharan Africa and South Asia over time",
                       className="chart-title"),
                html.P("Countries reporting each year. Totals vary with "
                       "reporting coverage.",
                       className="chart-subtitle"),
                dcc.Graph(id="p1-trend", config=PLOT_CONFIG),
                html.P(SOURCE_UNESCO, className="source-note"),
            ], className="chart-card"),
        ], className="chart-row"),
    ]


def _page2() -> list:
    return [
        html.Div([
            html.H2("Retention & Gender Gap"),
            html.P(
                "Where do students drop off between primary and secondary school, "
                "and where are gender enrolment gaps largest?"
            ),
        ], className="page-heading"),

        html.Div([
            html.Div([
                html.Div("Region", className="control-label"),
                dcc.Dropdown(
                    id="p2-region-filter",
                    options=REGION_OPTIONS,
                    value="ALL",
                    clearable=False,
                ),
            ], className="control-group"),
        ], className="control-row"),

        html.Div(
            "Data quality note: primary_to_secondary_drop_pp is an enrolment gap proxy, "
            "not a measured cohort transition rate. Countries where primary and secondary "
            "inputs derive from non-contemporaneous years are flagged [CAUTION] in "
            "docs/impact_assessment.md.",
            className="flag-caution",
        ),

        html.Div([
            html.Div([
                html.P("Retention cliff", className="chart-label"),
                html.P("Primary-to-secondary enrolment drop-off by income group",
                       className="chart-title"),
                html.P(
                    "Positive values indicate fewer students enrolled at secondary "
                    "than at primary level. Enrolment gap proxy.",
                    className="chart-subtitle",
                ),
                dcc.Graph(id="p2-boxplot", config=PLOT_CONFIG),
                html.P(SOURCE_UNESCO, className="source-note"),
            ], className="chart-card"),

            html.Div([
                html.P("Gender gap", className="chart-label"),
                html.P("Top 20 countries by secondary school gender enrolment gap",
                       className="chart-title"),
                html.P(
                    "Blue = more males enrolled. Red = more females enrolled. "
                    "Hover for data year. Libya's figure is from 1980.",
                    className="chart-subtitle",
                ),
                dcc.Graph(id="p2-gender-bar", config=PLOT_CONFIG),
                html.P(SOURCE_UNESCO, className="source-note"),
            ], className="chart-card"),
        ], className="chart-row"),
    ]


def _page3() -> list:
    return [
        html.Div([
            html.H2("Spending vs. Learning"),
            html.P(
                "Countries in the high-spend / low-LAYS quadrant are consuming "
                "education resources at above-median rates without producing "
                "above-median learning outcomes."
            ),
        ], className="page-heading"),

        html.Div([
            html.Div([
                html.Div("Annotate region", className="control-label"),
                dcc.Dropdown(
                    id="p3-region-filter",
                    options=REGION_OPTIONS,
                    value="ALL",
                    clearable=False,
                ),
            ], className="control-group"),
        ], className="control-row"),

        html.Div([
            html.P("Resource efficiency", className="chart-label"),
            html.P("Learning outcomes vs. education spending",
                   className="chart-title"),
            html.P(
                "Dotted lines show cross-section medians (LAYS = 8.01, spend = 4.25% GDP). "
                "ISO3 codes shown for the annotated region.",
                className="chart-subtitle",
            ),
            dcc.Graph(id="p3-scatter", config=PLOT_CONFIG),
            html.P(SOURCE_WB, className="source-note"),
        ], className="chart-card-full"),

        html.Div(className="divider"),

        html.Div([
            html.P("Priority countries", className="chart-label"),
            html.P("High-spend / low-LAYS countries",
                   className="chart-title"),
            html.P(
                "Spending above median (4.25% GDP) and LAYS below median (8.01). "
                "34 countries identified as highest-priority SDG 12 targets.",
                className="chart-subtitle",
            ),
            html.Div(id="p3-table"),
            html.P(SOURCE_WB, className="source-note"),
        ], className="chart-card-full"),
    ]


# ---------------------------------------------------------------------------
# App layout
# ---------------------------------------------------------------------------

# meta_tags sets the viewport so mobile browsers do not scale the page
# down to desktop width, allowing the CSS media queries to take effect.
app = Dash(
    __name__,
    title="EduWaste & Retention Diagnostic",
    suppress_callback_exceptions=True,
    meta_tags=[
        {
            "name": "viewport",
            "content": "width=device-width, initial-scale=1",
        }
    ],
)
server = app.server  # Expose Flask server for gunicorn

# Navigation items
_NAV = [
    ("tab-1", "Global Overview"),
    ("tab-2", "Retention & Gender Gap"),
    ("tab-3", "Spending vs. Learning"),
]

app.layout = html.Div(
    [
        html.Div(
            [
                # ---- Sidebar ----
                html.Div(
                    [
                        html.Div(
                            [
                                html.Div(
                                    [html.Span()],
                                    className="sidebar-brand-mark",
                                ),
                                html.H1("EduWaste & Retention"),
                                html.P("SDG 12 · 10Alytics Hackathon 2026"),
                            ],
                            className="sidebar-brand",
                        ),
                        html.Nav(
                            [
                                html.Div("Analysis", className="sidebar-section-label"),
                                *[
                                    html.Button(
                                        [html.Span(className="nav-dot"), label],
                                        id=f"nav-{tab_id}",
                                        className="nav-item",
                                        n_clicks=0,
                                    )
                                    for tab_id, label in _NAV
                                ],
                            ],
                            className="sidebar-nav",
                        ),
                        html.Div(
                            [
                                "Track 3: Education",
                                html.Br(),
                                "Data: Our World in Data / World Bank",
                            ],
                            className="sidebar-footer",
                        ),
                    ],
                    className="sidebar",
                ),
                # ---- Main column ----
                html.Div(
                    [
                        # Breadcrumb bar
                        html.Div(
                            [
                                html.Span("EduWaste & Retention",
                                          className="topbar-breadcrumb"),
                                html.Span(" / ", className="topbar-sep"),
                                html.Span(id="topbar-active",
                                          className="topbar-active"),
                            ],
                            className="topbar",
                        ),
                        dcc.Tabs(
                            id="tabs",
                            value="tab-1",
                            children=[
                                dcc.Tab(label=label, value=tab_id)
                                for tab_id, label in _NAV
                            ],
                            style={"display": "none"},
                        ),
                        html.Div(id="page-content", className="page-content"),
                    ],
                    className="main",
                ),
            ],
            className="shell",
        ),
    ],
    style={"background": BG, "minHeight": "100vh"},
)


# ---------------------------------------------------------------------------
# Callbacks — sidebar click → tab switch
# ---------------------------------------------------------------------------

_TAB_LABELS = {tab_id: label for tab_id, label in _NAV}

@app.callback(
    Output("tabs", "value"),
    Output("nav-tab-1", "className"),
    Output("nav-tab-2", "className"),
    Output("nav-tab-3", "className"),
    Output("topbar-active", "children"),
    Input("nav-tab-1", "n_clicks"),
    Input("nav-tab-2", "n_clicks"),
    Input("nav-tab-3", "n_clicks"),
    Input("tabs", "value"),
)
def switch_tab(n1, n2, n3, current_tab):
    from dash import ctx
    triggered = ctx.triggered_id
    if triggered in ("nav-tab-1", "nav-tab-2", "nav-tab-3"):
        mapping = {"nav-tab-1": "tab-1", "nav-tab-2": "tab-2", "nav-tab-3": "tab-3"}
        active = mapping[triggered]
    else:
        active = current_tab or "tab-1"
    classes = {
        "nav-tab-1": "nav-item active" if active == "tab-1" else "nav-item",
        "nav-tab-2": "nav-item active" if active == "tab-2" else "nav-item",
        "nav-tab-3": "nav-item active" if active == "tab-3" else "nav-item",
    }
    return (
        active,
        classes["nav-tab-1"],
        classes["nav-tab-2"],
        classes["nav-tab-3"],
        _TAB_LABELS.get(active, ""),
    )


# ---------------------------------------------------------------------------
# Callbacks — page content
# ---------------------------------------------------------------------------

@app.callback(Output("page-content", "children"), Input("tabs", "value"))
def render_page(tab: str):
    if tab == "tab-1":
        return _page1()
    if tab == "tab-2":
        return _page2()
    return _page3()


# ---------------------------------------------------------------------------
# Callbacks — Page 1 charts
# ---------------------------------------------------------------------------

@app.callback(
    Output("p1-choropleth", "figure"),
    Output("p1-region-bar", "figure"),
    Output("p1-trend", "figure"),
    Input("p1-income-filter", "value"),
)
def update_page1(income: str):
    df  = latest.copy() if income == "ALL" else latest[latest["income_group"] == income].copy()
    ydf = yearly.copy() if income == "ALL" else yearly[yearly["income_group"] == income].copy()
    return build_choropleth(df), build_region_bar(df), build_oos_trend(ydf)


# ---------------------------------------------------------------------------
# Callbacks — Page 2 charts
# ---------------------------------------------------------------------------

@app.callback(
    Output("p2-boxplot", "figure"),
    Output("p2-gender-bar", "figure"),
    Input("p2-region-filter", "value"),
)
def update_page2(region: str):
    df = latest.copy() if region == "ALL" else latest[latest["region"] == region].copy()
    return build_retention_boxplot(df), build_gender_gap_bar(df)


# ---------------------------------------------------------------------------
# Callbacks — Page 3 charts
# ---------------------------------------------------------------------------

@app.callback(
    Output("p3-scatter", "figure"),
    Output("p3-table", "children"),
    Input("p3-region-filter", "value"),
)
def update_page3(region: str):
    return build_lays_scatter(latest, highlight_region=region), build_quadrant_table(latest)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8050)
