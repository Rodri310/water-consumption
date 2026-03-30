"""
💧 How Thirsty Is Your AI?
Gamificação do consumo de água e energia de LLMs
Baseado em: arXiv 2505.09598 — "How Hungry is AI?"
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import math
from data import MODELS, get_models_df, get_equivalents, get_global_impact, SCALE_PRESETS

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="💧 How Thirsty Is Your AI?",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── CSS Styling ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

* { font-family: 'Inter', sans-serif; }

.stApp {
    background: linear-gradient(135deg, #0f172a 0%, #0c1a2e 40%, #0a1628 100%);
    color: #e2e8f0;
}

/* Hero */
.hero-title {
    font-size: 3.5rem;
    font-weight: 900;
    background: linear-gradient(135deg, #38bdf8, #818cf8, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    text-align: center;
    line-height: 1.1;
    margin-bottom: 0.3rem;
}
.hero-subtitle {
    text-align: center;
    color: #94a3b8;
    font-size: 1.15rem;
    margin-bottom: 0.2rem;
}
.hero-paper {
    text-align: center;
    color: #475569;
    font-size: 0.8rem;
    margin-bottom: 2rem;
}

/* Metric Cards */
.metric-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 1.4rem 1.2rem;
    text-align: center;
    backdrop-filter: blur(10px);
    transition: transform 0.2s, box-shadow 0.2s;
    height: 100%;
}
.metric-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 32px rgba(56,189,248,0.15);
}
.metric-icon { font-size: 2.2rem; margin-bottom: 0.4rem; }
.metric-value {
    font-size: 2rem;
    font-weight: 800;
    margin-bottom: 0.1rem;
}
.metric-label { color: #94a3b8; font-size: 0.82rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.05em; }
.metric-sub { color: #64748b; font-size: 0.75rem; margin-top: 0.2rem; }

/* Water Card */
.metric-card-water .metric-value { color: #38bdf8; }
/* Energy Card */
.metric-card-energy .metric-value { color: #fbbf24; }
/* Carbon Card */
.metric-card-carbon .metric-value { color: #34d399; }

/* Section headers */
.section-header {
    font-size: 1.4rem;
    font-weight: 700;
    color: #e2e8f0;
    margin-top: 2rem;
    margin-bottom: 0.8rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

/* Tank outer */
.tank-wrapper {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1rem;
}
.tank-label {
    color: #94a3b8;
    font-size: 0.9rem;
    text-align: center;
}

/* Equivalent cards */
.equiv-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 1rem;
    text-align: center;
    height: 100%;
}
.equiv-icon { font-size: 2rem; }
.equiv-value { font-size: 1.4rem; font-weight: 700; color: #38bdf8; margin: 0.2rem 0; }
.equiv-label { color: #cbd5e1; font-size: 0.82rem; font-weight: 600; }
.equiv-desc { color: #64748b; font-size: 0.72rem; margin-top: 0.2rem; }

/* Model Selector box */
.selector-box {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 1.5rem;
}

/* Global impact box */
.impact-box {
    background: linear-gradient(135deg, rgba(56,189,248,0.08), rgba(129,140,248,0.08));
    border: 1px solid rgba(56,189,248,0.2);
    border-radius: 16px;
    padding: 1.5rem;
    text-align: center;
}
.impact-big { font-size: 2.5rem; font-weight: 900; color: #38bdf8; }
.impact-desc { color: #94a3b8; font-size: 0.95rem; margin-top: 0.5rem; }

/* Divider */
.fancy-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(56,189,248,0.3), transparent);
    margin: 2rem 0;
}

/* Model description pill */
.model-pill {
    display: inline-block;
    background: rgba(56,189,248,0.1);
    border: 1px solid rgba(56,189,248,0.2);
    border-radius: 999px;
    padding: 0.3rem 1rem;
    color: #7dd3fc;
    font-size: 0.82rem;
    margin-bottom: 1rem;
}

/* Streamlit element overrides */
div[data-baseweb="select"] > div {
    background: rgba(255,255,255,0.06) !important;
    border-color: rgba(255,255,255,0.15) !important;
    color: #e2e8f0 !important;
    border-radius: 12px !important;
}
.stSlider [data-baseweb="slider"] { color: #38bdf8; }
label { color: #94a3b8 !important; font-size: 0.85rem !important; }

/* Footer */
.footer {
    text-align: center;
    color: #334155;
    font-size: 0.78rem;
    margin-top: 3rem;
    padding: 1.5rem 0;
    border-top: 1px solid rgba(255,255,255,0.05);
}
</style>
""", unsafe_allow_html=True)


# ─── Helper Functions ──────────────────────────────────────────────────────────

def make_water_tank_chart(fill_pct: float, color: str, water_ml: float) -> go.Figure:
    """Plotly-based water tank visualization (avoids SVG JS issues)."""
    fill_pct = max(1, min(99, fill_pct))
    empty_pct = 100 - fill_pct

    # Color based on fill level
    if fill_pct < 25:
        bar_color = "#22d3ee"
    elif fill_pct < 60:
        bar_color = "#f59e0b"
    else:
        bar_color = "#ef4444"

    fig = go.Figure()

    # Empty part (top)
    fig.add_trace(go.Bar(
        x=["Tanque"],
        y=[empty_pct],
        marker_color="rgba(255,255,255,0.04)",
        showlegend=False,
        hoverinfo="skip",
    ))

    # Water part (bottom)
    fig.add_trace(go.Bar(
        x=["Tanque"],
        y=[fill_pct],
        marker=dict(
            color=bar_color,
            opacity=0.85,
            line=dict(width=0),
        ),
        showlegend=False,
        text=f"{fill_pct:.0f}%",
        textposition="inside",
        textfont=dict(color="white", size=18, family="Inter"),
        hovertemplate=f"<b>{format_ml(water_ml)}</b> por query<extra></extra>",
    ))

    fig.update_layout(
        barmode="stack",
        xaxis=dict(showticklabels=False, showgrid=False, zeroline=False),
        yaxis=dict(
            range=[0, 100],
            tickvals=[0, 25, 50, 75, 100],
            ticktext=["0%", "25%", "50%", "75%", "100%"],
            tickfont=dict(color="#64748b", size=10),
            showgrid=True,
            gridcolor="rgba(255,255,255,0.06)",
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,23,42,0.5)",
        height=290,
        margin=dict(t=10, b=20, l=50, r=20),
        annotations=[
            dict(
                x=0, y=-12,
                xref="x", yref="y",
                text=f"<b>{format_ml(water_ml)}</b> por query",
                showarrow=False,
                font=dict(color=bar_color, size=12, family="Inter"),
                yanchor="top",
            )
        ],
        shapes=[
            dict(
                type="rect", x0=-0.45, x1=0.45, y0=0, y1=100,
                line=dict(color="rgba(255,255,255,0.15)", width=2),
                fillcolor="rgba(0,0,0,0)",
            )
        ],
    )
    return fig


def format_ml(val: float) -> str:
    if val >= 1000:
        return f"{val/1000:.2f} L"
    return f"{val:.1f} ml"


def format_energy(val: float) -> str:
    if val >= 1000:
        return f"{val/1000:.2f} kWh"
    return f"{val:.2f} Wh"


def format_carbon(val: float) -> str:
    if val >= 1000:
        return f"{val/1000:.2f} kg CO₂e"
    return f"{val:.1f} g CO₂e"


def format_number(n: float) -> str:
    if n >= 1e9:
        return f"{n/1e9:.2f}B"
    if n >= 1e6:
        return f"{n/1e6:.2f}M"
    if n >= 1e3:
        return f"{n/1e3:.1f}K"
    return f"{n:.2f}"


def make_gauge(value: float, title: str, color: str, suffix: str = "", max_val: float = None) -> go.Figure:
    """Compact gauge chart."""
    if max_val is None:
        max_val = value * 1.5 if value > 0 else 1
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number={"suffix": f" {suffix}", "font": {"size": 20, "color": color, "family": "Inter"}},
        title={"text": title, "font": {"size": 13, "color": "#94a3b8", "family": "Inter"}},
        gauge={
            "axis": {"range": [0, max_val], "tickcolor": "#475569", "tickfont": {"size": 10}},
            "bar": {"color": color, "thickness": 0.7},
            "bgcolor": "rgba(0,0,0,0)",
            "bordercolor": "rgba(255,255,255,0.1)",
            "steps": [
                {"range": [0, max_val * 0.33], "color": "rgba(34,211,238,0.05)"},
                {"range": [max_val * 0.33, max_val * 0.66], "color": "rgba(251,191,36,0.05)"},
                {"range": [max_val * 0.66, max_val], "color": "rgba(239,68,68,0.05)"},
            ],
        }
    ))
    fig.update_layout(
        height=180,
        margin=dict(t=30, b=10, l=20, r=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter"},
    )
    return fig


def hex_to_rgba(hex_color: str, alpha: float = 0.2) -> str:
    """Convert hex color to rgba() string for Plotly compatibility."""
    h = hex_color.lstrip('#')
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


def make_radar_chart(model_name: str) -> go.Figure:
    """Environmental profile radar chart for a model."""
    m = MODELS[model_name]
    # Normalize: higher = better
    max_water = max(v["water_ml"] for v in MODELS.values())
    max_energy = max(v["energy_wh"] for v in MODELS.values())
    max_carbon = max(v["carbon_g"] for v in MODELS.values())

    vals = [
        m["eco_score"],
        m["aii_score"] / 100,
        1 - (m["energy_wh"] / max_energy),
        1 - (m["water_ml"] / max_water),
        1 - (m["carbon_g"] / max_carbon),
    ]
    categories = ["Eco Score", "Inteligência", "Efic. Energética", "Efic. Hídrica", "Efic. Carbônica"]
    vals_closed = vals + [vals[0]]
    cats_closed = categories + [categories[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=vals_closed,
        theta=cats_closed,
        fill='toself',
        fillcolor=hex_to_rgba(m["color"], 0.2),
        line=dict(color=m["color"], width=2),
        name=model_name,
    ))
    fig.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(
                visible=True, range=[0, 1],
                tickfont=dict(size=9, color="#475569"),
                gridcolor="rgba(255,255,255,0.07)",
                linecolor="rgba(255,255,255,0.07)",
            ),
            angularaxis=dict(
                tickfont=dict(size=11, color="#94a3b8", family="Inter"),
                gridcolor="rgba(255,255,255,0.07)",
                linecolor="rgba(255,255,255,0.07)",
            ),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        height=280,
        margin=dict(t=20, b=20, l=40, r=40),
    )
    return fig


def make_comparison_bar(df: pd.DataFrame, metric: str, title: str, color_col: str = "Color") -> go.Figure:
    """Horizontal bar chart comparing all models on a metric."""
    df_sorted = df.sort_values(metric)
    fig = go.Figure(go.Bar(
        x=df_sorted[metric],
        y=df_sorted["Model"],
        orientation='h',
        marker=dict(
            color=df_sorted[color_col],
            line=dict(width=0),
        ),
        text=[f"{v:.1f}" for v in df_sorted[metric]],
        textposition='outside',
        textfont=dict(color="#94a3b8", size=10, family="Inter"),
    ))
    fig.update_layout(
        title=dict(text=title, font=dict(color="#cbd5e1", size=13, family="Inter")),
        xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.05)", tickfont=dict(color="#64748b", size=9)),
        yaxis=dict(tickfont=dict(color="#94a3b8", size=10, family="Inter")),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=320,
        margin=dict(t=40, b=20, l=10, r=60),
    )
    return fig


# ─── App Layout ───────────────────────────────────────────────────────────────

# HERO
st.markdown("""
<div style="padding: 2.5rem 0 1rem 0;">
  <div class="hero-title">💧 How Thirsty Is Your AI?</div>
  <div class="hero-subtitle">Visualize o impacto ambiental real de cada consulta que você faz a uma LLM</div>
  <div class="hero-paper">Baseado em: <em>How Hungry is AI? Benchmarking Energy, Water, and Carbon Footprint of LLM Inference</em></div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="fancy-divider"></div>', unsafe_allow_html=True)

with st.expander("Metodologia e Fórmulas do Paper"):
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        st.markdown("#### 💧 Pegada Hídrica")
        st.latex(r"""
        W_{total} = \left(\frac{E_{query}}{PUE} \times WUE_{site}\right) + \left(E_{query} \times WUE_{source}\right)
        """)
        st.markdown("""
        - **E_consulta**: Energia consumida por consulta (Wh)
        - **PUE**: Power Usage Effectiveness (eficiência da infra, típ. 1.1–1.2)
        - **WUE_site**: Água p/ resfriamento no datacenter (L/kWh)
        - **WUE_source**: Água p/ geração de eletricidade (L/kWh)
        """)
    with col_f2:
        st.markdown("#### 🌿 Pegada de Carbono")
        st.latex(r"""
        C_{total} = E_{query} \times CIF
        """)
        st.markdown("""
        - **CIF**: Carbon Intensity Factor (emissões por kWh, varia por região)
        - Modelos de raciocínio (CoT) como DeepSeek-R1 consomem **65x mais energia** que modelos padrão
        - Infraestrutura Azure pode reduzir footprint em até **70%** vs. datacenter padrão
        """)

st.markdown('<div class="fancy-divider"></div>', unsafe_allow_html=True)

# ─── Sidebar / Controls ───────────────────────────────────────────────────────
col_ctrl, col_main = st.columns([1, 2.5], gap="large")

with col_ctrl:
    st.markdown('<div class="selector-box">', unsafe_allow_html=True)
    st.markdown("#### 🎛️ Configure sua simulação")


    model_names = list(MODELS.keys())
    default_idx = model_names.index("GPT-4o")
    selected_model = st.selectbox(
        "🤖 Escolha o modelo LLM",
        model_names,
        index=default_idx,
        help="Selecione uma LLM para ver seu consumo ambiental"
    )

    m = MODELS[selected_model]
    st.markdown(f'<div class="model-pill">{m["icon"]} {m["company"]} · {m["category"]}</div>', unsafe_allow_html=True)
    st.caption(m["description"])

    n_queries = st.slider(
        "📊 Número de consultas",
        min_value=1,
        max_value=1000,
        value=10,
        step=1,
        format="%d consultas"
    )

    st.markdown("---")
    st.markdown("#### 🌍 Escala de Impacto Global")
    scale_label = st.selectbox(
        "Escala de consultas",
        list(SCALE_PRESETS.keys()),
        index=2,
        help="Simule o impacto de grandes volumes de consultas"
    )
    scale_n = SCALE_PRESETS[scale_label]
    st.markdown('</div>', unsafe_allow_html=True)


# ─── Compute metrics ─────────────────────────────────────────────────────────
equivalents, total_water, total_energy, total_carbon = get_equivalents(
    m["water_ml"], m["energy_wh"], m["carbon_g"], n_queries
)
global_impact = get_global_impact(m["water_ml"], scale_n)

# ─── Main Panel ──────────────────────────────────────────────────────────────
with col_main:
    # Metric Cards
    st.markdown('<p class="section-header">Impacto de <strong>{:,} consultas</strong> no {} {}</p>'.format(
        n_queries, m["icon"], selected_model), unsafe_allow_html=True)

    mc1, mc2, mc3 = st.columns(3)
    with mc1:
        st.markdown(f"""
        <div class="metric-card metric-card-water">
          <div class="metric-icon">💧</div>
          <div class="metric-value">{format_ml(total_water)}</div>
          <div class="metric-label">Água Consumida</div>
          <div class="metric-sub">{format_ml(m['water_ml'])} por consulta</div>
        </div>""", unsafe_allow_html=True)

    with mc2:
        st.markdown(f"""
        <div class="metric-card metric-card-energy">
          <div class="metric-icon">⚡</div>
          <div class="metric-value">{format_energy(total_energy)}</div>
          <div class="metric-label">Energia Consumida</div>
          <div class="metric-sub">{format_energy(m['energy_wh'])} por consulta</div>
        </div>""", unsafe_allow_html=True)

    with mc3:
        st.markdown(f"""
        <div class="metric-card metric-card-carbon">
          <div class="metric-icon">🌿</div>
          <div class="metric-value">{format_carbon(total_carbon)}</div>
          <div class="metric-label">Carbono Emitido</div>
          <div class="metric-sub">{format_carbon(m['carbon_g'])} por consulta</div>
        </div>""", unsafe_allow_html=True)

    st.markdown('<div class="fancy-divider"></div>', unsafe_allow_html=True)

    # Radar chart — full width
    st.markdown('<p class="section-header">Perfil Ambiental</p>', unsafe_allow_html=True)
    st.caption("Comparação multidimensional normalizada do modelo selecionado")
    st.plotly_chart(make_radar_chart(selected_model), use_container_width=True)

# ─── Real-World Equivalents ─────────────────────────────────────────────────
scale_equivalents, scale_water, scale_energy, scale_carbon = get_equivalents(
    m["water_ml"], m["energy_wh"], m["carbon_g"], scale_n
)
st.markdown('<div class="fancy-divider"></div>', unsafe_allow_html=True)
st.markdown(f'<p class="section-header">Isso equivale a... ({scale_label})</p>', unsafe_allow_html=True)
st.caption("Traduções do impacto ambiental para situações cotidianas")

equiv_cols = st.columns(len(scale_equivalents))
for col, eq in zip(equiv_cols, scale_equivalents):
    with col:
        st.markdown(f"""
        <div class="equiv-card">
          <div class="equiv-icon">{eq['icon']}</div>
          <div class="equiv-value">{format_number(eq['value'])}</div>
          <div class="equiv-unit" style="color:#64748b; font-size:0.72rem; margin-bottom:0.3rem;">{eq['unit']}</div>
          <div class="equiv-label">{eq['label']}</div>
          <div class="equiv-sub equiv-desc">{eq['description']}</div>
        </div>""", unsafe_allow_html=True)

# ─── Comparison Charts ───────────────────────────────────────────────────────
st.markdown('<div class="fancy-divider"></div>', unsafe_allow_html=True)
st.markdown('<p class="section-header">Comparação entre Modelos</p>', unsafe_allow_html=True)
st.caption("Consumo por consulta de todos os modelos — valores do paper arXiv 2505.09598")

df = get_models_df()
chart_metric = st.radio(
    "Métrica",
    ["Water (ml)", "Energy (Wh)", "Carbon (gCO₂e)"],
    horizontal=True,
    label_visibility="collapsed"
)
metric_titles = {
    "Water (ml)": "💧 Consumo de Água por Consulta (ml)",
    "Energy (Wh)": "⚡ Consumo de Energia por Consulta (Wh)",
    "Carbon (gCO₂e)": "🌿 Emissão de Carbono por Consulta (gCO₂e)",
}
st.plotly_chart(make_comparison_bar(df, chart_metric, metric_titles[chart_metric]), use_container_width=True)

# ─── Global Impact ───────────────────────────────────────────────────────────
st.markdown('<div class="fancy-divider"></div>', unsafe_allow_html=True)
st.markdown(f'<p class="section-header">Impacto em Escala Global — {scale_label}</p>', unsafe_allow_html=True)

gi_col1, gi_col2 = st.columns(2)

with gi_col1:
    liters = global_impact["total_liters"]
    if liters >= 1e9:
        liters_str = f"{liters/1e9:.2f}B L"
    elif liters >= 1e6:
        liters_str = f"{liters/1e6:.2f}M L"
    elif liters >= 1e3:
        liters_str = f"{liters/1e3:.1f}K L"
    else:
        liters_str = f"{liters:.2f} L"
    st.markdown(f"""
    <div class="impact-box">
      <div class="impact-big">💧 {liters_str}</div>
      <div class="impact-desc">de água consumida com {scale_label} consultas no modelo {m['icon']} {selected_model}</div>
    </div>""", unsafe_allow_html=True)

with gi_col2:
    people = global_impact["people_drinking_year"]
    if people >= 1e6:
        people_str = f"{people/1e6:.1f}M"
    elif people >= 1e3:
        people_str = f"{people/1e3:.1f}K"
    else:
        people_str = f"{people:.0f}"
    st.markdown(f"""
    <div class="impact-box">
      <div class="impact-big">👥 {people_str}</div>
      <div class="impact-desc">pessoas teriam água potável por 1 ano com esse volume (730 L/pessoa/ano)</div>
    </div>""", unsafe_allow_html=True)


# ─── Footer ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
  💧 How Thirsty Is Your AI? &nbsp;·&nbsp;
  Criado por <strong>Rodrigo Pinto</strong> &nbsp;·&nbsp;
  Baseado em "How Hungry is AI? Benchmarking Energy, Water, and Carbon Footprint of LLM Inference" &nbsp;·&nbsp;
  <a href="https://arxiv.org/html/2505.09598v1" target="_blank" style="color:#38bdf8; text-decoration:none;">arxiv.org/html/2505.09598v1</a> &nbsp;·&nbsp;
  Desenvolvido com Streamlit · Python
</div>
""", unsafe_allow_html=True)
