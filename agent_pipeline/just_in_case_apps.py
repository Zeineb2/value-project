# dashboard.py
#ken ll fazet elli zedthom makhedmoush
import json
import pandas as pd
import plotly.express as px
import dash
from dash import dcc, html, Input, Output, State, ctx

# === Load structured indicators ===
DATA_PATH = "data/structured/improved_structured_indicators.json"
with open(DATA_PATH, "r", encoding="utf-8") as f:
    raw = json.load(f)

df = pd.DataFrame(raw).dropna(subset=["CanonicalIndicator", "Value", "Year"])
df["Year"] = df["Year"].astype(int)

# === LLM Setup ===
from langchain_ollama import OllamaLLM
from langchain.prompts import PromptTemplate

llm = OllamaLLM(model="mistral:instruct", temperature=0.3)

qa_prompt = PromptTemplate(
    input_variables=["facts", "question"],
    template="""
You are an economic analyst. Use ONLY the facts to answer.

Facts:
{facts}

Question: {question}

Answer:
"""
)

decision_prompt = PromptTemplate(
    input_variables=["facts"],
    template="""
You are a macro-policy advisor. Based on the indicators below, say whether
to tighten monetary policy, loosen, or take no action, and explain briefly.

Indicators:
{facts}

Recommendation:
"""
)

# === Dash Layout ===
app = dash.Dash(__name__)
app.title = "Smart Economic Dashboard"

app.layout = html.Div([
    html.H1("📊 Economic Indicator Dashboard"),

    html.Div([
        html.Label("Select Indicator"),
        dcc.Dropdown(
            id="indicator-dropdown",
            options=[{"label": ind, "value": ind} for ind in sorted(df["CanonicalIndicator"].unique())],
            value="Inflation"
        )
    ], style={"width": "30%", "margin-bottom": "20px"}),

    dcc.Graph(id="indicator-graph"),

    html.H2("🧠 Ask a Question"),
    dcc.Textarea(id="user-question", placeholder="E.g. How did inflation change since 2020?", style={"width": "100%", "height": 100}),
    html.Button("Get Insights", id="run-agent", n_clicks=0),

    dcc.Loading(
        id="loading-box",
        type="circle",
        children=html.Div([
            html.H3("🧠 Reasoning Output"),
            html.Div(id="qa-output", style={"whiteSpace": "pre-wrap", "border": "1px solid #ddd", "padding": "10px"}),
            html.H3("⚖️ Policy Suggestion"),
            html.Div(id="policy-output", style={"whiteSpace": "pre-wrap", "border": "1px solid #ddd", "padding": "10px"})
        ])
    )
])

# === Graph Callback ===
@app.callback(
    Output("indicator-graph", "figure"),
    Input("indicator-dropdown", "value")
)
def update_graph(selected_indicator):
    dff = (
        df[df["CanonicalIndicator"] == selected_indicator]
        .groupby("Year", as_index=False)["Value"].mean()
        .sort_values("Year")
    )
    return px.line(dff, x="Year", y="Value", markers=True, title=f"{selected_indicator} Trend")


# === Fast Callback (No background) ===
@app.callback(
    Output("qa-output", "children"),
    Output("policy-output", "children"),
    Input("run-agent", "n_clicks"),
    State("user-question", "value"),
    prevent_initial_call=True
)
def run_agents(n_clicks, question):
    if not question:
        return "", ""

    # Keyword filtering for relevant indicators
    keywords = ["gdp", "growth", "inflation", "employment", "exchange", "rate", "deficit", "debt"]
    question_lower = question.lower()
    relevant_rows = df[df["CanonicalIndicator"].str.lower().apply(
        lambda name: any(k in name for k in keywords if k in question_lower)
    )]

    if relevant_rows.empty:
        relevant_rows = df[df["Year"] >= 2018]
    else:
        relevant_rows = relevant_rows[relevant_rows["Year"] >= 2018]

    relevant_rows = relevant_rows.head(50)  # cap to reduce overload

    facts_text = "\n".join(
        f"{row['CanonicalIndicator']} {row['Year']}: {row['Value']} {row.get('Unit') or ''}"
        for _, row in relevant_rows.iterrows()
    )

    reasoning = (qa_prompt | llm).invoke({"facts": facts_text, "question": question})
    policy    = (decision_prompt | llm).invoke({"facts": facts_text})

    return reasoning.strip(), policy.strip()


# === Run Server ===
if __name__ == "__main__":
    app.run(debug=True)
