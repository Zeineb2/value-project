# === Ultra-Modern Smart Economic Dashboard ===
import json
from pathlib import Path

import dash
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Input, Output, State, dcc, html
from flask_caching import Cache
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate

# ------------------------------------------------------------------
# Data
# ------------------------------------------------------------------
DATA_PATH = Path("data/structured/improved_structured_indicators.json")
with DATA_PATH.open(encoding="utf-8") as f:
    raw = json.load(f)

df = (
    pd.DataFrame(raw)
    .dropna(subset=["CanonicalIndicator", "Value", "Year"])
    .assign(Year=lambda x: x["Year"].astype(int))
)

# Tooltip metadata (optional)
indicator_meta: dict[str, str] = {}
META_PATH = Path("data/economic_indicators.json")
if META_PATH.exists():
    with META_PATH.open(encoding="utf-8") as f:
        meta_raw = json.load(f)
    for entry in meta_raw:
        key = entry.get("CanonicalIndicator") or entry.get("indicator") or entry.get("name")
        if key:
            indicator_meta[key] = entry.get("description", "")

# ------------------------------------------------------------------
# LLM setup
# ------------------------------------------------------------------
llm = OllamaLLM(model="mistral:instruct", temperature=0.3)

# Quick connectivity ping (prints only)
try:
    llm.invoke("ping")
except Exception as e:
    print(f"⚠️ Ollama connection error: {e}")

qa_prompt = PromptTemplate.from_template(
    """
You are an economic analyst. Use ONLY the facts below to answer the question.

Facts:
{facts}

Question: {question}

Answer:
"""
)

decision_prompt = PromptTemplate.from_template(
    """
You are a macro-policy advisor. Based on the indicators below, recommend
whether the central bank should tighten, loosen, or maintain monetary
policy, and justify briefly.

Indicators:
{facts}

Recommendation:
"""
)

# ------------------------------------------------------------------
# Dash app with ultra-modern theme
# ------------------------------------------------------------------
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Nexus Economic Intelligence"
server = app.server

# Simple in‑memory cache (for LLM calls)
cache = Cache(app.server, config={"CACHE_TYPE": "SimpleCache", "CACHE_DEFAULT_TIMEOUT": 1800})

chart_choices = [
    {"label": "🌊 Flow Charts", "value": "line"},
    {"label": "⚡ Pulse Bars", "value": "bar"},
    {"label": "🎯 Focus Points", "value": "scatter"},
    {"label": "🏔️ Terrain View", "value": "area"},
]

# ----- Layout ------------------------------------------------------
app.layout = html.Div(
    id="main-container",
    children=[
        # Animated background
        html.Div(
            className="background-animation",
            children=[
                html.Div(className="floating-shapes shape-1"),
                html.Div(className="floating-shapes shape-2"),
                html.Div(className="floating-shapes shape-3"),
                html.Div(className="floating-shapes shape-4"),
                html.Div(className="floating-shapes shape-5"),
            ]
        ),
        
        # Glassmorphism navigation bar
        html.Nav(
            className="navbar-glass",
            children=[
                html.Div(
                    className="nav-brand",
                    children=[
                        html.Div(className="nav-logo", children="⚡"),
                        html.Span("NEXUS", className="nav-title"),
                        html.Span("Economic Intelligence", className="nav-subtitle"),
                    ]
                ),
                html.Div(
                    className="nav-actions",
                    children=[
                        html.Button(
                            className="nav-btn active",
                            id="nav-analytics",
                            children=[html.I(className="icon"), "Analytics"],
                        ),
                        html.Button(
                            className="nav-btn",
                            id="nav-insights",
                            children=[html.I(className="icon"), "AI Insights"],
                        ),
                        html.Div(className="nav-indicator"),
                    ]
                ),
            ]
        ),
        
        # Main content area
        html.Main(
            className="main-content",
            children=[
                # Analytics Panel
                html.Div(
                    id="analytics-panel",
                    className="content-panel active",
                    children=[
                        # Hero stats section
                        html.Section(
                            className="hero-stats",
                            children=[
                                html.Div(
                                    className="stat-card pulse-card",
                                    children=[
                                        html.Div(className="stat-icon", children="📊"),
                                        html.Div(className="stat-content", children=[
                                            html.H3("Real-time", className="stat-title"),
                                            html.P("Market Analysis", className="stat-desc"),
                                        ]),
                                    ]
                                ),
                                html.Div(
                                    className="stat-card glow-card",
                                    children=[
                                        html.Div(className="stat-icon", children="🧠"),
                                        html.Div(className="stat-content", children=[
                                            html.H3("AI-Powered", className="stat-title"),
                                            html.P("Deep Insights", className="stat-desc"),
                                        ]),
                                    ]
                                ),
                                html.Div(
                                    className="stat-card shimmer-card",
                                    children=[
                                        html.Div(className="stat-icon", children="⚡"),
                                        html.Div(className="stat-content", children=[
                                            html.H3("Instant", className="stat-title"),
                                            html.P("Processing", className="stat-desc"),
                                        ]),
                                    ]
                                ),
                            ]
                        ),
                        
                        # Control center
                        html.Section(
                            className="control-center",
                            children=[
                                html.Div(
                                    className="control-panel",
                                    children=[
                                        html.H2("Mission Control", className="section-title"),
                                        
                                        # Indicators selector
                                        html.Div(
                                            className="control-group",
                                            children=[
                                                html.Label("Economic Indicators", className="control-label"),
                                                html.Div(
                                                    className="dropdown-container",
                                                    children=[
                                                        dcc.Dropdown(
                                                            id="indicator-dropdown",
                                                            options=[
                                                                {"label": ind, "value": ind}
                                                                for ind in sorted(df["CanonicalIndicator"].unique())
                                                            ],
                                                            value=["Inflation"],
                                                            multi=True,
                                                            className="modern-dropdown",
                                                        ),
                                                        html.Div(
                                                            className="info-tooltip",
                                                            id="indicator-help",
                                                            children="ℹ️",
                                                        ),
                                                    ]
                                                ),
                                                dbc.Tooltip(
                                                    id="indicator-tooltip",
                                                    target="indicator-help",
                                                    children="Hover to see indicator descriptions",
                                                ),
                                            ]
                                        ),
                                        
                                        # Chart type and year controls
                                        html.Div(
                                            className="control-row",
                                            children=[
                                                html.Div(
                                                    className="control-group half",
                                                    children=[
                                                        html.Label("Visualization", className="control-label"),
                                                        dcc.Dropdown(
                                                            id="chart-type",
                                                            options=chart_choices,
                                                            value="line",
                                                            className="modern-dropdown",
                                                        ),
                                                    ]
                                                ),
                                                html.Div(
                                                    className="control-group half",
                                                    children=[
                                                        html.Label("Analytics Options", className="control-label"),
                                                        html.Div(
                                                            className="toggle-group",
                                                            children=[
                                                                dbc.Checklist(
                                                                    id="toggle-sma",
                                                                    options=[{"label": "Smooth Trends", "value": "sma"}],
                                                                    value=[],
                                                                    className="modern-checklist",
                                                                ),
                                                                html.Button(
                                                                    "Export Data",
                                                                    id="download-button",
                                                                    className="export-btn",
                                                                ),
                                                            ]
                                                        ),
                                                    ]
                                                ),
                                            ]
                                        ),
                                        
                                        # Year range slider
                                        html.Div(
                                            className="control-group",
                                            children=[
                                                html.Label("Time Horizon", className="control-label"),
                                                dcc.RangeSlider(
                                                    id="year-slider",
                                                    min=df["Year"].min(),
                                                    max=df["Year"].max(),
                                                    value=[2018, df["Year"].max()],
                                                    marks={
                                                        y: {
                                                            "label": str(y),
                                                            "style": {"color": "#64ffda", "fontWeight": "500"}
                                                        }
                                                        for y in range(df["Year"].min(), df["Year"].max() + 1, 2)
                                                    },
                                                    step=1,
                                                    className="neon-slider",
                                                ),
                                            ]
                                        ),
                                    ]
                                ),
                            ]
                        ),
                        
                        # Visualization area
                        html.Section(
                            className="visualization-area",
                            children=[
                                html.Div(
                                    className="chart-container",
                                    children=[
                                        dcc.Graph(
                                            id="indicator-graph",
                                            className="main-chart",
                                            config={
                                                'displayModeBar': True,
                                                'displaylogo': False,
                                                'modeBarButtonsToRemove': ['pan2d', 'lasso2d', 'select2d']
                                            }
                                        ),
                                    ]
                                ),
                                html.Div(
                                    className="insights-panel",
                                    children=[
                                        html.H3("AI Analysis", className="insights-title"),
                                        html.Div(
                                            id="chart-summary",
                                            className="insights-content",
                                        ),
                                    ]
                                ),
                            ]
                        ),
                    ]
                ),
                
                # AI Insights Panel
                html.Div(
                    id="insights-panel",
                    className="content-panel",
                    children=[
                        html.Section(
                            className="ai-interface",
                            children=[
                                html.Div(
                                    className="ai-header",
                                    children=[
                                        html.Div(
                                            className="ai-avatar",
                                            children=[
                                                html.Div(className="avatar-glow"),
                                                html.Span("🧠", className="avatar-emoji"),
                                            ]
                                        ),
                                        html.Div(
                                            className="ai-title-group",
                                            children=[
                                                html.H2("Economic Oracle", className="ai-title"),
                                                html.P("Advanced AI Analysis Engine", className="ai-subtitle"),
                                            ]
                                        ),
                                    ]
                                ),
                                
                                html.Div(
                                    className="query-interface",
                                    children=[
                                        html.Div(
                                            className="input-group",
                                            children=[
                                                dcc.Textarea(
                                                    id="user-question",
                                                    placeholder="Ask me anything about economic trends, forecasts, or policy implications...",
                                                    className="ai-input",
                                                ),
                                                html.Button(
                                                    [
                                                        html.Span("Analyze", className="btn-text"),
                                                        html.Div(className="btn-glow"),
                                                    ],
                                                    id="run-agent",
                                                    className="ai-submit-btn",
                                                ),
                                            ]
                                        ),
                                    ]
                                ),
                                
                                html.Div(
                                    className="results-area",
                                    children=[
                                        dcc.Loading(
                                            type="graph",
                                            color="#64ffda",
                                            className="custom-loading",
                                            children=[
                                                html.Div(
                                                    className="result-card analysis-card",
                                                    children=[
                                                        html.Div(
                                                            className="result-header",
                                                            children=[
                                                                html.Span("🎯", className="result-icon"),
                                                                html.H3("Analysis Results", className="result-title"),
                                                            ]
                                                        ),
                                                        html.Div(
                                                            id="qa-output",
                                                            className="result-content",
                                                        ),
                                                    ]
                                                ),
                                                html.Div(
                                                    className="result-card policy-card",
                                                    children=[
                                                        html.Div(
                                                            className="result-header",
                                                            children=[
                                                                html.Span("💡", className="result-icon"),
                                                                html.H3("Policy Recommendations", className="result-title"),
                                                            ]
                                                        ),
                                                        html.Div(
                                                            id="policy-output",
                                                            className="result-content",
                                                        ),
                                                    ]
                                                ),
                                            ]
                                        ),
                                    ]
                                ),
                            ]
                        ),
                    ]
                ),
            ]
        ),
        
        # Hidden download component
        dcc.Download(id="download-data"),
    ]
)

# ------------------------------------------------------------------
# Tooltip content callback
# ------------------------------------------------------------------
@app.callback(
    Output("indicator-tooltip", "children"),
    Input("indicator-dropdown", "value"),
)
def update_tooltip(selected):
    if not selected:
        return "Select indicator(s) to view descriptions."
    descriptions = [f"• {ind}: {indicator_meta.get(ind, 'No description')}" for ind in selected]
    return "\n".join(descriptions)

# ------------------------------------------------------------------
# Navigation callbacks
# ------------------------------------------------------------------
@app.callback(
    Output("analytics-panel", "className"),
    Output("insights-panel", "className"),
    Output("nav-analytics", "className"),
    Output("nav-insights", "className"),
    Input("nav-analytics", "n_clicks"),
    Input("nav-insights", "n_clicks"),
    prevent_initial_call=True,
)
def toggle_panels(analytics_clicks, insights_clicks):
    ctx = dash.callback_context
    if not ctx.triggered:
        return "content-panel active", "content-panel", "nav-btn active", "nav-btn"
    
    button_id = ctx.triggered[0]["prop_id"].split(".")[0]
    
    if button_id == "nav-analytics":
        return "content-panel active", "content-panel", "nav-btn active", "nav-btn"
    else:
        return "content-panel", "content-panel active", "nav-btn", "nav-btn active"

# ------------------------------------------------------------------
# Chart and analysis callbacks
# ------------------------------------------------------------------
@app.callback(
    Output("indicator-graph", "figure"),
    Output("chart-summary", "children"),
    Input("indicator-dropdown", "value"),
    Input("year-slider", "value"),
    Input("chart-type", "value"),
    Input("toggle-sma", "value"),
)
def update_graph(selected_inds, year_range, chart_type, sma_checked):
    show_sma = "sma" in (sma_checked or [])
    
    if not selected_inds:
        empty_fig = go.Figure()
        empty_fig.update_layout(
            title="Select indicators to unlock insights",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#64ffda", size=16),
            title_font_size=24,
            title_x=0.5,
            height=500,
        )
        return empty_fig, "🎯 Select economic indicators to begin your analysis journey."

    dff = df[df["CanonicalIndicator"].isin(selected_inds) & df["Year"].between(*year_range)].copy()
    if dff.empty:
        empty_fig = go.Figure()
        empty_fig.update_layout(
            title="No data constellation found",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#64ffda", size=16),
            title_font_size=24,
            title_x=0.5,
            height=500,
        )
        return empty_fig, "⚠️ No data points discovered in the selected time dimension."

    if show_sma:
        try:
            dff = (
                dff.sort_values(["CanonicalIndicator", "Year"])
                .groupby("CanonicalIndicator")
                .rolling(window=3, on="Year", min_periods=1)["Value"]
                .mean()
                .reset_index()
            )
            dff["CanonicalIndicator"] = dff["CanonicalIndicator"] + " (Smooth)"
        except Exception as e:
            return go.Figure(), f"❌ Error in trend smoothing: {e}"
    else:
        dff = dff.groupby(["Year", "CanonicalIndicator"], as_index=False)["Value"].mean()

    title = f"Economic Pulse: {', '.join(selected_inds)} | {year_range[0]}–{year_range[1]}"
    
    # Ultra-modern color palette with neon accents
    colors = [
        '#64ffda', '#ff6b9d', '#c77dff', '#7c3aed', '#06d6a0', 
        '#f72585', '#4cc9f0', '#ffbe0b', '#fb8500', '#219ebc'
    ]
    
    # Create figure based on chart type
    if chart_type == "bar":
        fig = px.bar(dff, x="Year", y="Value", color="CanonicalIndicator", 
                     barmode="group", title=title, color_discrete_sequence=colors)
        fig.update_traces(marker_line_width=0, opacity=0.8)
    elif chart_type == "scatter":
        fig = px.scatter(dff, x="Year", y="Value", color="CanonicalIndicator", 
                        title=title, color_discrete_sequence=colors, size_max=15)
        fig.update_traces(marker=dict(size=12, line=dict(width=2, color='rgba(100,255,218,0.3)')))
    elif chart_type == "area":
        fig = px.area(dff, x="Year", y="Value", color="CanonicalIndicator", 
                     title=title, color_discrete_sequence=colors)
        fig.update_traces(opacity=0.7)
    else:
        fig = px.line(dff, x="Year", y="Value", color="CanonicalIndicator", 
                     markers=True, title=title, color_discrete_sequence=colors)
        fig.update_traces(line=dict(width=4), marker=dict(size=8))

    # Ultra-modern styling
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#64ffda", family="'Orbitron', monospace"),
        title=dict(
            font_size=20,
            x=0.5,
            font_color="#64ffda",
            font_family="'Orbitron', monospace"
        ),
        xaxis=dict(
            showgrid=True,
            gridcolor="rgba(100,255,218,0.1)",
            tickfont=dict(size=12, color="#64ffda"),
            title_font=dict(size=14, color="#64ffda"),
            showline=True,
            linecolor="rgba(100,255,218,0.3)",
            mirror=True
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="rgba(100,255,218,0.1)",
            tickfont=dict(size=12, color="#64ffda"),
            title_font=dict(size=14, color="#64ffda"),
            showline=True,
            linecolor="rgba(100,255,218,0.3)",
            mirror=True
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0.7)",
            bordercolor="rgba(100,255,218,0.3)",
            borderwidth=1,
            font=dict(size=12, color="#64ffda")
        ),
        margin=dict(l=60, r=60, t=80, b=60),
        height=500,
        hovermode='x unified'
    )
    
    # Enhanced hover templates
    fig.update_traces(
        hovertemplate="<b>%{fullData.name}</b><br>" +
                      "Year: %{x}<br>" +
                      "Value: %{y:.2f}<br>" +
                      "<extra></extra>"
    )

    facts_text = "\n".join(f"{row['CanonicalIndicator']} {row['Year']}: {row['Value']}" for _, row in dff.iterrows())

    @cache.memoize()
    def cached_summary(facts, question):
        return (qa_prompt | llm).invoke({"facts": facts, "question": question})

    try:
        summary = cached_summary(facts_text, f"Provide a concise analysis of {', '.join(selected_inds)} trends over the selected period.")
        safe_summary = f"🔍 {summary.strip()}"
    except Exception as e:
        safe_summary = f"⚠️ Analysis temporarily unavailable: {e}"

    return fig, safe_summary

@app.callback(
    Output("download-data", "data"),
    Input("download-button", "n_clicks"),
    State("indicator-dropdown", "value"),
    State("year-slider", "value"),
    prevent_initial_call=True,
)
def download_csv(_, indicators, year_range):
    if not indicators:
        return None
    filtered = df[df["CanonicalIndicator"].isin(indicators) & df["Year"].between(*year_range)]
    return dcc.send_data_frame(filtered.to_csv, filename="economic_indicators.csv", index=False)

@app.callback(
    Output("qa-output", "children"),
    Output("policy-output", "children"),
    Input("run-agent", "n_clicks"),
    State("user-question", "value"),
    prevent_initial_call=True,
)
def run_llm(_, question):
    if not question:
        return "🤖 Ready to analyze economic data. Ask me anything!", "💡 Policy insights will appear here."

    recent = df[df["Year"] >= 2018].head(50)
    facts_text = "\n".join(
        f"{row['CanonicalIndicator']} {row['Year']}: {row['Value']} {row.get('Unit') or ''}"
        for _, row in recent.iterrows()
    )

    @cache.memoize()
    def cached_reasoning(facts, q):
        return (qa_prompt | llm).invoke({"facts": facts, "question": q})

    @cache.memoize()
    def cached_policy(facts):
        return (decision_prompt | llm).invoke({"facts": facts})

    try:
        reasoning = cached_reasoning(facts_text, question)
        policy = cached_policy(facts_text)
        safe_reasoning = f"🎯 {reasoning.strip()}"
        safe_policy = f"💡 {policy.strip()}"
    except Exception as e:
        safe_reasoning = f"⚠️ Analysis temporarily unavailable: {e}"
        safe_policy = "💡 Policy recommendations temporarily unavailable."

    return safe_reasoning, safe_policy

# ------------------------------------------------------------------
# Enhanced CSS styling
# ------------------------------------------------------------------
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;800;900&family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
        <style>
            * {
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }
            
            body {
                font-family: 'Inter', sans-serif;
                background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
                color: #64ffda;
                overflow-x: hidden;
            }
            
            #main-container {
                min-height: 100vh;
                position: relative;
            }
            
            /* Animated Background */
            .background-animation {
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                z-index: -1;
                overflow: hidden;
            }
            
            .floating-shapes {
                position: absolute;
                border-radius: 50%;
                background: linear-gradient(45deg, #64ffda, #7c3aed);
                opacity: 0.1;
                animation: float 20s infinite ease-in-out;
            }
            
            .shape-1 {
                width: 100px;
                height: 100px;
                top: 20%;
                left: 10%;
                animation-delay: 0s;
            }
            
            .shape-2 {
                width: 150px;
                height: 150px;
                top: 60%;
                right: 20%;
                animation-delay: -5s;
            }
            
            .shape-3 {
                width: 80px;
                height: 80px;
                bottom: 30%;
                left: 30%;
                animation-delay: -10s;
            }
            
            .shape-4 {
                width: 120px;
                height: 120px;
                top: 10%;
                right: 10%;
                animation-delay: -15s;
            }
            
            .shape-5 {
                width: 60px;
                height: 60px;
                bottom: 10%;
                right: 40%;
                animation-delay: -7s;
            }
            
            @keyframes float {
                0%, 100% { transform: translateY(0px) rotate(0deg); }
                25% { transform: translateY(-20px) rotate(90deg); }
                50% { transform: translateY(-40px) rotate(180deg); }
                75% { transform: translateY(-20px) rotate(270deg); }
            }
            
            /* Navigation Bar */
            .navbar-glass {
                position: fixed;
                top: 20px;
                left: 50%;
                transform: translateX(-50%);
                width: calc(100% - 40px);
                max-width: 1200px;
                height: 70px;
                background: rgba(0, 0, 0, 0.8);
                backdrop-filter: blur(20px);
                border: 1px solid rgba(100, 255, 218, 0.2);
                border-radius: 35px;
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 0 30px;
                z-index: 1000;
                transition: all 0.3s ease;
            }
            
            .navbar-glass:hover {
                border-color: rgba(100, 255, 218, 0.4);
                box-shadow: 0 0 30px rgba(100, 255, 218, 0.2);
            }
            
            .nav-brand {
                display: flex;
                align-items: center;
                gap: 15px;
            }
            
            .nav-logo {
                width: 40px;
                height: 40px;
                background: linear-gradient(135deg, #64ffda, #7c3aed);
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 20px;
                animation: pulse 2s infinite;
            }
            
            @keyframes pulse {
                0% { box-shadow: 0 0 0 0 rgba(100, 255, 218, 0.7); }
                70% { box-shadow: 0 0 0 10px rgba(100, 255, 218, 0); }
                100% { box-shadow: 0 0 0 0 rgba(100, 255, 218, 0); }
            }
            
            .nav-title {
                font-family: 'Orbitron', monospace;
                font-size: 20px;
                font-weight: 700;
                color: #64ffda;
            }
            
            .nav-subtitle {
                font-size: 12px;
                color: #64ffda;
                opacity: 0.7;
            }
            
            .nav-actions {
                display: flex;
                align-items: center;
                gap: 10px;
                position: relative;
            }
            
            .nav-btn {
                background: none;
                border: none;
                color: #64ffda;
                padding: 12px 24px;
                border-radius: 25px;
                font-size: 14px;
                font-weight: 500;
                cursor: pointer;
                transition: all 0.3s ease;
                position: relative;
                overflow: hidden;
            }
            
            .nav-btn::before {
                content: '';
                position: absolute;
                top: 0;
                left: -100%;
                width: 100%;
                height: 100%;
                background: linear-gradient(90deg, transparent, rgba(100, 255, 218, 0.2), transparent);
                transition: left 0.5s ease;
            }
            
            .nav-btn:hover::before {
                left: 100%;
            }
            
            .nav-btn.active {
                background: rgba(100, 255, 218, 0.1);
                border: 1px solid rgba(100, 255, 218, 0.3);
                box-shadow: 0 0 20px rgba(100, 255, 218, 0.2);
            }
            
            .nav-btn:hover {
                background: rgba(100, 255, 218, 0.05);
                transform: translateY(-2px);
            }
            
            /* Main Content */
            .main-content {
                margin-top: 120px;
                padding: 0 20px;
                max-width: 1400px;
                margin-left: auto;
                margin-right: auto;
            }
            
            .content-panel {
                display: none;
                animation: fadeIn 0.5s ease-in-out;
            }
            
            .content-panel.active {
                display: block;
            }
            
            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(20px); }
                to { opacity: 1; transform: translateY(0); }
            }
            
            /* Hero Stats */
            .hero-stats {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 30px;
                margin-bottom: 60px;
            }
            
            .stat-card {
                background: rgba(0, 0, 0, 0.6);
                backdrop-filter: blur(20px);
                border: 1px solid rgba(100, 255, 218, 0.2);
                border-radius: 20px;
                padding: 30px;
                display: flex;
                align-items: center;
                gap: 20px;
                transition: all 0.3s ease;
                cursor: pointer;
                overflow: hidden;
                position: relative;
            }
            
            .stat-card::before {
                content: '';
                position: absolute;
                top: 0;
                left: -100%;
                width: 100%;
                height: 100%;
                background: linear-gradient(90deg, transparent, rgba(100, 255, 218, 0.1), transparent);
                transition: left 0.7s ease;
            }
            
            .stat-card:hover::before {
                left: 100%;
            }
            
            .stat-card:hover {
                transform: translateY(-5px);
                border-color: rgba(100, 255, 218, 0.4);
                box-shadow: 0 10px 40px rgba(100, 255, 218, 0.2);
            }
            
            .pulse-card {
                animation: cardPulse 3s infinite;
            }
            
            @keyframes cardPulse {
                0% { box-shadow: 0 0 0 0 rgba(100, 255, 218, 0.1); }
                70% { box-shadow: 0 0 0 10px rgba(100, 255, 218, 0); }
                100% { box-shadow: 0 0 0 0 rgba(100, 255, 218, 0); }
            }
            
            .glow-card {
                animation: cardGlow 2s infinite alternate;
            }
            
            @keyframes cardGlow {
                from { box-shadow: 0 0 20px rgba(124, 58, 237, 0.3); }
                to { box-shadow: 0 0 40px rgba(124, 58, 237, 0.5); }
            }
            
            .shimmer-card {
                background: linear-gradient(45deg, rgba(0, 0, 0, 0.6), rgba(100, 255, 218, 0.1), rgba(0, 0, 0, 0.6));
                background-size: 200% 200%;
                animation: shimmer 3s infinite;
            }
            
            @keyframes shimmer {
                0% { background-position: 0% 50%; }
                50% { background-position: 100% 50%; }
                100% { background-position: 0% 50%; }
            }
            
            .stat-icon {
                width: 60px;
                height: 60px;
                background: linear-gradient(135deg, #64ffda, #7c3aed);
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 24px;
                flex-shrink: 0;
            }
            
            .stat-title {
                font-family: 'Orbitron', monospace;
                font-size: 18px;
                font-weight: 600;
                color: #64ffda;
                margin-bottom: 5px;
            }
            
            .stat-desc {
                font-size: 14px;
                color: #64ffda;
                opacity: 0.8;
            }
            
            /* Control Center */
            .control-center {
                margin-bottom: 60px;
            }
            
            .control-panel {
                background: rgba(0, 0, 0, 0.6);
                backdrop-filter: blur(20px);
                border: 1px solid rgba(100, 255, 218, 0.2);
                border-radius: 25px;
                padding: 40px;
                position: relative;
                overflow: hidden;
            }
            
            .control-panel::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 2px;
                background: linear-gradient(90deg, transparent, #64ffda, transparent);
                animation: scan 3s infinite;
            }
            
            @keyframes scan {
                0% { transform: translateX(-100%); }
                100% { transform: translateX(100%); }
            }
            
            .section-title {
                font-family: 'Orbitron', monospace;
                font-size: 28px;
                font-weight: 700;
                color: #64ffda;
                margin-bottom: 30px;
                text-align: center;
                position: relative;
            }
            
            .section-title::after {
                content: '';
                position: absolute;
                bottom: -10px;
                left: 50%;
                transform: translateX(-50%);
                width: 100px;
                height: 2px;
                background: linear-gradient(90deg, transparent, #64ffda, transparent);
            }
            
            .control-group {
                margin-bottom: 30px;
            }
            
            .control-group.half {
                flex: 1;
            }
            
            .control-row {
                display: flex;
                gap: 30px;
                align-items: start;
            }
            
            .control-label {
                display: block;
                font-size: 16px;
                font-weight: 600;
                color: #64ffda;
                margin-bottom: 15px;
                font-family: 'Orbitron', monospace;
            }
            
            .dropdown-container {
                position: relative;
                display: flex;
                align-items: center;
                gap: 15px;
            }
            
            .modern-dropdown {
                flex: 1;
            }
            
            .modern-dropdown .Select-control {
                background: rgba(0, 0, 0, 0.8) !important;
                border: 1px solid rgba(100, 255, 218, 0.3) !important;
                border-radius: 12px !important;
                padding: 8px !important;
                box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3) !important;
                transition: all 0.3s ease !important;
            }
            
            .modern-dropdown .Select-control:hover {
                border-color: rgba(100, 255, 218, 0.5) !important;
                box-shadow: 0 0 20px rgba(100, 255, 218, 0.2) !important;
            }
            
            .modern-dropdown .Select-value-label {
                color: #64ffda !important;
                font-weight: 500 !important;
            }
            
            .modern-dropdown .Select-placeholder {
                color: rgba(100, 255, 218, 0.6) !important;
            }
            
            .modern-dropdown .Select-arrow {
                border-top-color: #64ffda !important;
            }
            
            .modern-dropdown .Select-menu-outer {
                background: rgba(0, 0, 0, 0.95) !important;
                border: 1px solid rgba(100, 255, 218, 0.3) !important;
                border-radius: 12px !important;
                box-shadow: 0 10px 40px rgba(0, 0, 0, 0.5) !important;
                backdrop-filter: blur(20px) !important;
            }
            
            .modern-dropdown .Select-option {
                background: transparent !important;
                color: #64ffda !important;
                padding: 12px 16px !important;
                transition: all 0.2s ease !important;
            }
            
            .modern-dropdown .Select-option:hover {
                background: rgba(100, 255, 218, 0.1) !important;
            }
            
            .modern-dropdown .Select-option.is-selected {
                background: rgba(100, 255, 218, 0.2) !important;
            }
            
            .info-tooltip {
                width: 30px;
                height: 30px;
                background: linear-gradient(135deg, #64ffda, #7c3aed);
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                cursor: pointer;
                transition: all 0.3s ease;
                font-size: 14px;
            }
            
            .info-tooltip:hover {
                transform: scale(1.1);
                box-shadow: 0 0 20px rgba(100, 255, 218, 0.3);
            }
            
            .toggle-group {
                display: flex;
                align-items: center;
                gap: 20px;
            }
            
            .modern-checklist {
                color: #64ffda !important;
            }
            
            .modern-checklist .form-check-input {
                background-color: rgba(0, 0, 0, 0.8) !important;
                border: 1px solid rgba(100, 255, 218, 0.3) !important;
                border-radius: 6px !important;
            }
            
            .modern-checklist .form-check-input:checked {
                background-color: #64ffda !important;
                border-color: #64ffda !important;
            }
            
            .export-btn {
                background: linear-gradient(135deg, #64ffda, #7c3aed);
                border: none;
                color: #0a0a0a;
                padding: 12px 24px;
                border-radius: 12px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s ease;
                position: relative;
                overflow: hidden;
            }
            
            .export-btn::before {
                content: '';
                position: absolute;
                top: 0;
                left: -100%;
                width: 100%;
                height: 100%;
                background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
                transition: left 0.5s ease;
            }
            
            .export-btn:hover::before {
                left: 100%;
            }
            
            .export-btn:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 30px rgba(100, 255, 218, 0.3);
            }
            
            .neon-slider {
                margin-top: 20px;
            }
            
            .neon-slider .rc-slider-track {
                background: linear-gradient(90deg, #64ffda, #7c3aed) !important;
                height: 6px !important;
                border-radius: 3px !important;
            }
            
            .neon-slider .rc-slider-handle {
                background: #64ffda !important;
                border: 3px solid #0a0a0a !important;
                width: 20px !important;
                height: 20px !important;
                margin-top: -7px !important;
                box-shadow: 0 0 20px rgba(100, 255, 218, 0.5) !important;
            }
            
            .neon-slider .rc-slider-handle:hover {
                box-shadow: 0 0 30px rgba(100, 255, 218, 0.8) !important;
            }
            
            .neon-slider .rc-slider-rail {
                background: rgba(100, 255, 218, 0.2) !important;
                height: 6px !important;
                border-radius: 3px !important;
            }
            
            /* Visualization Area */
            .visualization-area {
                display: grid;
                grid-template-columns: 2fr 1fr;
                gap: 30px;
                margin-bottom: 60px;
            }
            
            .chart-container {
                background: rgba(0, 0, 0, 0.6);
                backdrop-filter: blur(20px);
                border: 1px solid rgba(100, 255, 218, 0.2);
                border-radius: 20px;
                padding: 30px;
                position: relative;
                overflow: hidden;
            }
            
            .chart-container::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: linear-gradient(45deg, transparent, rgba(100, 255, 218, 0.05), transparent);
                animation: chartShimmer 8s infinite;
            }
            
            @keyframes chartShimmer {
                0% { transform: translateX(-100%) translateY(-100%); }
                100% { transform: translateX(100%) translateY(100%); }
            }
            
            .main-chart {
                position: relative;
                z-index: 1;
            }
            
            .insights-panel {
                background: rgba(0, 0, 0, 0.6);
                backdrop-filter: blur(20px);
                border: 1px solid rgba(100, 255, 218, 0.2);
                border-radius: 20px;
                padding: 30px;
                height: fit-content;
                position: relative;
                overflow: hidden;
            }
            
            .insights-panel::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 2px;
                background: linear-gradient(90deg, transparent, #7c3aed, transparent);
                animation: insightScan 4s infinite;
            }
            
            @keyframes insightScan {
                0% { transform: translateX(-100%); }
                100% { transform: translateX(100%); }
            }
            
            .insights-title {
                font-family: 'Orbitron', monospace;
                font-size: 20px;
                font-weight: 600;
                color: #64ffda;
                margin-bottom: 20px;
                text-align: center;
            }
            
            .insights-content {
                font-size: 14px;
                line-height: 1.6;
                color: #64ffda;
                opacity: 0.9;
            }
            
            /* AI Interface */
            .ai-interface {
                max-width: 1000px;
                margin: 0 auto;
            }
            
            .ai-header {
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 30px;
                margin-bottom: 50px;
                padding: 40px;
                background: rgba(0, 0, 0, 0.6);
                backdrop-filter: blur(20px);
                border: 1px solid rgba(100, 255, 218, 0.2);
                border-radius: 25px;
                position: relative;
                overflow: hidden;
            }
            
            .ai-header::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: linear-gradient(45deg, transparent, rgba(124, 58, 237, 0.1), transparent);
                animation: aiHeaderGlow 6s infinite;
            }
            
            @keyframes aiHeaderGlow {
                0%, 100% { opacity: 0; }
                50% { opacity: 1; }
            }
            
            .ai-avatar {
                position: relative;
                width: 100px;
                height: 100px;
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 1;
            }
            
            .avatar-glow {
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: linear-gradient(45deg, #64ffda, #7c3aed);
                border-radius: 50%;
                animation: avatarSpin 8s infinite linear;
            }
            
            @keyframes avatarSpin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            
            .avatar-emoji {
                font-size: 40px;
                position: relative;
                z-index: 2;
                animation: avatarPulse 2s infinite;
            }
            
            @keyframes avatarPulse {
                0%, 100% { transform: scale(1); }
                50% { transform: scale(1.1); }
            }
            
            .ai-title-group {
                text-align: center;
                z-index: 1;
            }
            
            .ai-title {
                font-family: 'Orbitron', monospace;
                font-size: 32px;
                font-weight: 700;
                color: #64ffda;
                margin-bottom: 10px;
                text-shadow: 0 0 20px rgba(100, 255, 218, 0.5);
            }
            
            .ai-subtitle {
                font-size: 16px;
                color: #64ffda;
                opacity: 0.8;
                font-weight: 500;
            }
            
            .query-interface {
                margin-bottom: 50px;
            }
            
            .input-group {
                display: flex;
                flex-direction: column;
                gap: 20px;
                background: rgba(0, 0, 0, 0.6);
                backdrop-filter: blur(20px);
                border: 1px solid rgba(100, 255, 218, 0.2);
                border-radius: 20px;
                padding: 30px;
                position: relative;
                overflow: hidden;
            }
            
            .input-group::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 1px;
                background: linear-gradient(90deg, transparent, #64ffda, transparent);
                animation: inputGlow 3s infinite;
            }
            
            @keyframes inputGlow {
                0% { transform: translateX(-100%); }
                100% { transform: translateX(100%); }
            }
            
            .ai-input {
                background: rgba(0, 0, 0, 0.8);
                border: 1px solid rgba(100, 255, 218, 0.3);
                border-radius: 15px;
                padding: 20px;
                font-size: 16px;
                color: #64ffda;
                resize: vertical;
                min-height: 120px;
                font-family: 'Inter', sans-serif;
                transition: all 0.3s ease;
            }
            
            .ai-input:focus {
                outline: none;
                border-color: #64ffda;
                box-shadow: 0 0 20px rgba(100, 255, 218, 0.3);
            }
            
            .ai-input::placeholder {
                color: rgba(100, 255, 218, 0.6);
            }
            
            .ai-submit-btn {
                background: linear-gradient(135deg, #64ffda, #7c3aed);
                border: none;
                color: #0a0a0a;
                padding: 15px 40px;
                border-radius: 25px;
                font-size: 18px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s ease;
                position: relative;
                overflow: hidden;
                align-self: center;
            }
            
            .ai-submit-btn::before {
                content: '';
                position: absolute;
                top: 0;
                left: -100%;
                width: 100%;
                height: 100%;
                background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
                transition: left 0.5s ease;
            }
            
            .ai-submit-btn:hover::before {
                left: 100%;
            }
            
            .ai-submit-btn:hover {
                transform: translateY(-3px);
                box-shadow: 0 15px 40px rgba(100, 255, 218, 0.4);
            }
            
            .btn-glow {
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: linear-gradient(45deg, #64ffda, #7c3aed);
                border-radius: 25px;
                opacity: 0;
                transition: opacity 0.3s ease;
            }
            
            .ai-submit-btn:hover .btn-glow {
                opacity: 0.2;
            }
            
            .btn-text {
                position: relative;
                z-index: 1;
            }
            
            /* Results Area */
            .results-area {
                display: grid;
                gap: 30px;
            }
            
            .result-card {
                background: rgba(0, 0, 0, 0.6);
                backdrop-filter: blur(20px);
                border: 1px solid rgba(100, 255, 218, 0.2);
                border-radius: 20px;
                padding: 30px;
                position: relative;
                overflow: hidden;
            }
            
            .analysis-card::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 3px;
                background: linear-gradient(90deg, transparent, #64ffda, transparent);
                animation: analysisGlow 4s infinite;
            }
            
            @keyframes analysisGlow {
                0% { transform: translateX(-100%); }
                100% { transform: translateX(100%); }
            }
            
            .policy-card::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 3px;
                background: linear-gradient(90deg, transparent, #7c3aed, transparent);
                animation: policyGlow 4s infinite;
                animation-delay: 2s;
            }
            
            @keyframes policyGlow {
                0% { transform: translateX(-100%); }
                100% { transform: translateX(100%); }
            }
            
            .result-header {
                display: flex;
                align-items: center;
                gap: 15px;
                margin-bottom: 20px;
            }
            
            .result-icon {
                font-size: 24px;
                animation: iconBounce 2s infinite;
            }
            
            @keyframes iconBounce {
                0%, 100% { transform: translateY(0); }
                50% { transform: translateY(-5px); }
            }
            
            .result-title {
                font-family: 'Orbitron', monospace;
                font-size: 22px;
                font-weight: 600;
                color: #64ffda;
            }
            
            .result-content {
                font-size: 16px;
                line-height: 1.7;
                color: #64ffda;
                opacity: 0.9;
                white-space: pre-wrap;
            }
            
            /* Custom Loading */
            .custom-loading {
                position: relative;
            }
            
            .custom-loading .dash-spinner {
                border-color: #64ffda !important;
            }
            
            /* Responsive Design */
            @media (max-width: 768px) {
                .navbar-glass {
                    top: 10px;
                    width: calc(100% - 20px);
                    padding: 0 20px;
                }
                
                .main-content {
                    margin-top: 100px;
                    padding: 0 15px;
                }
                
                .hero-stats {
                    grid-template-columns: 1fr;
                }
                
                .control-row {
                    flex-direction: column;
                    gap: 20px;
                }
                
                .visualization-area {
                    grid-template-columns: 1fr;
                }
                
                .ai-header {
                    flex-direction: column;
                    gap: 20px;
                }
                
                .ai-title {
                    font-size: 24px;
                }
                
                .section-title {
                    font-size: 22px;
                }
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)