import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np

st.set_page_config(
    page_title="Global CO₂ Emissions",
    page_icon="🌍",
    layout="wide",
)

st.markdown("""
<style>
    .stApp { background-color: #ffffff; }
    section[data-testid="stSidebar"] { background-color: #f8fafc; }
    .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1100px; }

    .kpi-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.4rem 1.5rem;
        text-align: center;
    }
    .kpi-label {
        font-size: 0.72rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 600;
        margin-bottom: 8px;
    }
    .kpi-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.1;
    }
    .kpi-value-sm {
        font-size: 1.5rem;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.2;
    }
    .kpi-sub { font-size: 0.78rem; color: #94a3b8; margin-top: 5px; }
    .kpi-badge {
        display: inline-block;
        font-size: 0.75rem;
        font-weight: 600;
        padding: 3px 12px;
        border-radius: 20px;
        margin-top: 8px;
    }
    .kpi-up   { background: #fef2f2; color: #dc2626; }
    .kpi-down { background: #f0fdf4; color: #16a34a; }

    hr { border-color: #e2e8f0 !important; margin: 1.5rem 0 !important; }
</style>
""", unsafe_allow_html=True)


def base_layout(title, height=500):
    return dict(
        title=dict(
            text=title,
            font=dict(size=18, color="#0f172a", family="Arial, sans-serif"),
            x=0,
            xanchor="left",
            pad=dict(l=0, b=12),
        ),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(family="Arial, sans-serif", color="#374151", size=14),
        height=height,
        margin=dict(l=60, r=30, t=70, b=60),
        xaxis=dict(
            showgrid=False,
            linecolor="#e2e8f0",
            tickfont=dict(size=13, color="#374151"),
            title_font=dict(size=14, color="#374151"),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#f1f5f9",
            gridwidth=1,
            linecolor="#ffffff",
            tickfont=dict(size=13, color="#374151"),
            title_font=dict(size=14, color="#374151"),
        ),
        hoverlabel=dict(
            bgcolor="white",
            bordercolor="#e2e8f0",
            font=dict(size=13, color="#0f172a"),
        ),
    )


@st.cache_data
def load_data():
    df = pd.read_csv("owid-co2-data.csv")
    df = df[df["iso_code"].notna() & ~df["iso_code"].astype(str).str.startswith("OWID")]
    df = df[df["year"] >= 1950]
    return df


df = load_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Filters")
    selected_year = st.slider("Year", 1950, 2022, 2022)
    top_n = st.slider("Top N countries (bar chart)", 5, 15, 10)
    default_countries = ["China", "United States", "India", "Russia", "Germany", "United Kingdom"]
    trend_countries = st.multiselect(
        "Countries (trend chart)",
        sorted(df["country"].unique()),
        default=default_countries,
    )
    st.divider()
    st.caption("**Data:** Our World in Data\n\n**Source:** Global Carbon Project\n\n**License:** CC BY 4.0")

# ── Derived data ──────────────────────────────────────────────────────────────
df_year   = df[df["year"] == selected_year].dropna(subset=["co2"])
df_percap = df_year.dropna(subset=["co2_per_capita"])

global_total  = df_year["co2"].sum()
top_emitter   = df_year.loc[df_year["co2"].idxmax(), "country"]
top_emitter_v = df_year["co2"].max()
top_percap    = df_percap.loc[df_percap["co2_per_capita"].idxmax(), "country"]
top_percap_v  = df_percap["co2_per_capita"].max()
global_2000   = df[df["year"] == 2000]["co2"].sum()
pct_change    = ((global_total - global_2000) / global_2000) * 100

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("## 🌍 Global CO₂ Emissions Dashboard")
st.caption("Tracking carbon emissions by country, over time, and against economic output · 1950–2022")
st.divider()

# ── KPI Cards ─────────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">Global Total CO₂ ({selected_year})</div>
        <div class="kpi-value">{global_total:,.0f}</div>
        <div class="kpi-sub">million tonnes</div>
    </div>""", unsafe_allow_html=True)
with k2:
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">Largest Emitter</div>
        <div class="kpi-value-sm">{top_emitter}</div>
        <div class="kpi-sub">{top_emitter_v:,.0f} Mt CO₂</div>
    </div>""", unsafe_allow_html=True)
with k3:
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">Highest Per Capita</div>
        <div class="kpi-value-sm">{top_percap}</div>
        <div class="kpi-sub">{top_percap_v:.1f} tonnes per person</div>
    </div>""", unsafe_allow_html=True)
with k4:
    badge_cls = "kpi-up" if pct_change > 0 else "kpi-down"
    arrow = "▲" if pct_change > 0 else "▼"
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">Change Since 2000</div>
        <div class="kpi-value">{abs(pct_change):.1f}%</div>
        <span class="kpi-badge {badge_cls}">{arrow} vs year 2000</span>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Chart 1: Top N Total Emitters ─────────────────────────────────────────────
top_df = df_year.nlargest(top_n, "co2")[["country", "co2"]].sort_values("co2")
bar_colors = ["#f97316" if c == top_df["country"].iloc[-1] else "#93c5fd" for c in top_df["country"]]

fig_bar = go.Figure(go.Bar(
    x=top_df["co2"],
    y=top_df["country"],
    orientation="h",
    marker_color=bar_colors,
    marker_line_width=0,
    text=[f"{v:,.0f}" for v in top_df["co2"]],
    textposition="outside",
    textfont=dict(size=12, color="#374151"),
    hovertemplate="<b>%{y}</b><br>CO₂: %{x:,.0f} Mt<extra></extra>",
))
layout1 = base_layout(f"Top {top_n} CO₂ Emitters — {selected_year}", height=max(420, top_n * 45 + 100))
layout1["margin"] = dict(l=130, r=80, t=70, b=50)
layout1["xaxis"].update(title="CO₂ (million tonnes)", showgrid=True, gridcolor="#f1f5f9")
layout1["yaxis"].update(showgrid=False, tickfont=dict(size=13))
fig_bar.update_layout(**layout1)
st.plotly_chart(fig_bar, use_container_width=True)

st.divider()

# ── Chart 2: Emissions Over Time ──────────────────────────────────────────────
if trend_countries:
    trend_df = df[df["country"].isin(trend_countries)].dropna(subset=["co2"])
    color_seq = ["#f97316", "#2563eb", "#16a34a", "#dc2626", "#7c3aed", "#0891b2", "#db2777"]
    country_colors = {c: color_seq[i % len(color_seq)] for i, c in enumerate(trend_countries)}

    fig_line = go.Figure()
    for country in trend_countries:
        cdf = trend_df[trend_df["country"] == country]
        fig_line.add_trace(go.Scatter(
            x=cdf["year"], y=cdf["co2"],
            mode="lines",
            name=country,
            line=dict(color=country_colors[country], width=2.5),
            hovertemplate=f"<b>{country}</b><br>Year: %{{x}}<br>CO₂: %{{y:,.0f}} Mt<extra></extra>",
        ))

    layout2 = base_layout("CO₂ Emissions Over Time", height=500)
    layout2["xaxis"].update(title="Year", dtick=10)
    layout2["yaxis"].update(title="CO₂ (million tonnes)")
    layout2["legend"] = dict(
        orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
        font=dict(size=13), bgcolor="rgba(0,0,0,0)",
    )
    fig_line.update_layout(**layout2)
    st.plotly_chart(fig_line, use_container_width=True)
else:
    st.info("Select at least one country in the sidebar.")

st.divider()

# ── Chart 3: Top 15 Per Capita Emitters ───────────────────────────────────────
percap_df = df_percap.nlargest(15, "co2_per_capita")[["country", "co2_per_capita"]].sort_values("co2_per_capita")
bar_colors_pc = ["#f97316" if c == percap_df["country"].iloc[-1] else "#93c5fd" for c in percap_df["country"]]

fig_percap = go.Figure(go.Bar(
    x=percap_df["co2_per_capita"],
    y=percap_df["country"],
    orientation="h",
    marker_color=bar_colors_pc,
    marker_line_width=0,
    text=[f"{v:.1f}" for v in percap_df["co2_per_capita"]],
    textposition="outside",
    textfont=dict(size=12, color="#374151"),
    hovertemplate="<b>%{y}</b><br>CO₂ per capita: %{x:.1f} tonnes<extra></extra>",
))
layout3 = base_layout(f"Top 15 CO₂ Emitters Per Capita — {selected_year}", height=520)
layout3["margin"] = dict(l=130, r=80, t=70, b=50)
layout3["xaxis"].update(title="CO₂ per capita (tonnes per person)", showgrid=True, gridcolor="#f1f5f9")
layout3["yaxis"].update(showgrid=False, tickfont=dict(size=13))
fig_percap.update_layout(**layout3)
st.plotly_chart(fig_percap, use_container_width=True)

st.divider()

# ── Chart 4: Emissions by Source ──────────────────────────────────────────────
source_country = st.selectbox(
    "Select country for source breakdown",
    sorted(df["country"].unique()),
    index=sorted(df["country"].unique()).index("China"),
)

src_cols = {"Coal": "coal_co2", "Oil": "oil_co2", "Gas": "gas_co2", "Cement": "cement_co2", "Flaring": "flaring_co2"}
src_df   = df[df["country"] == source_country][["year"] + list(src_cols.values())].fillna(0)
src_df   = src_df[src_df["year"] >= 1960]
palette  = ["#1d4ed8", "#0891b2", "#16a34a", "#d97706", "#dc2626"]

fig_src = go.Figure()
for (label, col), color in zip(src_cols.items(), palette):
    fig_src.add_trace(go.Bar(
        x=src_df["year"], y=src_df[col],
        name=label,
        marker_color=color,
        marker_line_width=0,
        hovertemplate=f"<b>{label}</b><br>Year: %{{x}}<br>CO₂: %{{y:,.1f}} Mt<extra></extra>",
    ))

layout4 = base_layout(f"Emissions by Source — {source_country}", height=500)
layout4["barmode"] = "stack"
layout4["xaxis"].update(title="Year", dtick=10)
layout4["yaxis"].update(title="CO₂ (million tonnes)")
layout4["legend"] = dict(
    orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
    font=dict(size=13), bgcolor="rgba(0,0,0,0)",
)
fig_src.update_layout(**layout4)
st.plotly_chart(fig_src, use_container_width=True)

st.divider()

# ── Key Findings ──────────────────────────────────────────────────────────────
st.markdown("### Key Findings")
c1, c2, c3 = st.columns(3)
with c1:
    st.info("**Q1 — Who emits the most?**\n\nChina and the US account for over 40% of global CO₂. But the ranking flips on a per-capita basis — Gulf states and Australia top that list, showing population size masks per-person impact.")
with c2:
    st.warning("**Q2 — Total vs. per capita**\n\nIndia ranks 3rd in total emissions but sits near the global average per capita (~2t/person). Absolute totals unfairly penalize large populations in climate negotiations.")
with c3:
    st.success("**Q3 — Wealth & emissions**\n\nWealthier nations emit more per person — but France and Sweden are outliers. Both are high-income with low per-capita emissions, proving clean energy transitions are achievable without sacrificing prosperity.")