from __future__ import annotations
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

PROCESS_IMAGE = "image.png"

# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="AI Biomass Gasification Tool",
    layout="wide",
)

# =========================================================
# CUSTOM CSS
# =========================================================
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(to bottom right,#08111f,#0f1d2e,#102235);
        color: white;
    }
    .main-title {
        font-size: 2.6rem;
        font-weight: 800;
        color: #4dd6ff;
        margin-bottom: 0.3rem;
    }
    .sub {
        color: #d5e7f5;
        margin-bottom: 1.2rem;
    }
    
    /* تصميم خاص لنسبة H2/CO لجعلها بارزة */
    .highlight-card {
        background: linear-gradient(135deg, rgba(0, 255, 255, 0.15), rgba(0, 150, 255, 0.1));
        border: 2px solid #4dd6ff;
        padding: 25px;
        border-radius: 20px;
        text-align: center;
        box-shadow: 0px 0px 20px rgba(77, 214, 255, 0.3);
        margin-bottom: 20px;
    }
    .highlight-value {
        font-size: 3.5rem;
        font-weight: 900;
        color: #4dd6ff;
        text-shadow: 0 0 10px rgba(77, 214, 255, 0.5);
    }
    
    .metric-card {
        background: rgba(255,255,255,0.05);
        border-radius: 16px;
        padding: 16px;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.08);
    }
    .metric-title {
        color: #8ed8ff;
        font-size: 0.95rem;
    }
    .metric-value {
        font-size: 1.7rem;
        font-weight: 700;
        color: white;
    }
    img {
        border-radius: 22px;
        box-shadow: 0px 0px 35px rgba(0,255,255,0.22);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# TITLE
# =========================================================
st.markdown('<div class="main-title">AI Solar Biomass Gasification Simulator</div>', unsafe_allow_html=True)
st.markdown('<div class="sub">Industrial-scale AI tool for syngas prediction and gasification optimization.</div>', unsafe_allow_html=True)

# =========================================================
# IMAGE
# =========================================================
st.image(PROCESS_IMAGE, use_container_width=True)

# =========================================================
# SIDEBAR INPUTS
# =========================================================
with st.sidebar:
    st.header("User Input")
    biomass_type = st.selectbox("Biomass Type", ["Wood", "Rice Husk", "Bagasse", "Corn Stover", "Sawdust"])
    
    st.subheader("Ultimate Analysis (%)")
    carbon = st.number_input("Carbon (C%)", 30.0, 70.0, 50.0)
    hydrogen = st.number_input("Hydrogen (H%)", 1.0, 10.0, 6.0)
    oxygen = st.number_input("Oxygen (O%)", 10.0, 60.0, 42.0)
    nitrogen = st.number_input("Nitrogen (N%)", 0.0, 10.0, 1.0)
    sulfur = st.number_input("Sulfur (S%)", 0.0, 5.0, 0.2)

    st.subheader("Proximate Analysis (%)")
    moisture = st.number_input("Moisture (%)", 0.0, 50.0, 10.0)
    volatile = st.number_input("Volatile Matter (%)", 20.0, 90.0, 70.0)
    fixed_carbon = st.number_input("Fixed Carbon (%)", 1.0, 40.0, 15.0)
    ash = st.number_input("Ash (%)", 0.0, 25.0, 5.0)

    st.subheader("Operating Conditions")
    temperature = st.slider("Gasifier Temperature (K)", 900, 1400, 1200)
    steam_ratio = st.slider("Steam/Biomass Ratio", 0.1, 2.0, 1.0)
    solar_share = st.slider("Solar Heat Share (%)", 0, 45, 22)
    feed_rate = st.slider("Biomass Feed Rate (t/h)", 1, 10, 2)

# =========================================================
# AI CALCULATIONS
# =========================================================
h2 = (carbon * 0.22 + hydrogen * 5.2 + steam_ratio * 10 + solar_share * 0.28 + (temperature - 1000) * 0.02)
co = (carbon * 0.85 + fixed_carbon * 0.9 + temperature * 0.015)
co2 = (oxygen * 0.45 + moisture * 0.6 + ash * 0.5 - solar_share * 0.22)
ch4 = (volatile * 0.12 - temperature * 0.003 + 5)

h2, co, co2, ch4 = max(h2, 1), max(co, 1), max(co2, 1), max(ch4, 0.5)
total = h2 + co + co2 + ch4
h2_pct, co_pct, co2_pct, ch4_pct = (h2/total*100), (co/total*100), (co2/total*100), (ch4/total*100)

ratio = h2_pct / max(co_pct, 0.1)
syngas_flow = feed_rate * 480 + solar_share * 12

# =========================================================
# OUTPUT METRICS
# =========================================================
st.write("")
st.subheader("Primary AI Optimization Result")

# عرض الـ H2/CO Ratio بشكل منفرد وواضح جداً
st.markdown(
    f"""
    <div class="highlight-card">
        <div style="color: #8ed8ff; font-size: 1.2rem; margin-bottom: 10px;">OPTIMIZED H₂ / CO RATIO</div>
        <div class="highlight-value">{ratio:.2f}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.subheader("Additional Industrial Parameters")
c1, c2 = st.columns(2)
with c1:
    st.markdown(f'<div class="metric-card"><div class="metric-title">Syngas Flow</div><div class="metric-value">{syngas_flow:.0f} NL/s</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="metric-card"><div class="metric-title">CO₂ Reduction</div><div class="metric-value">{solar_share*1.2:.0f}%</div></div>', unsafe_allow_html=True)

# =========================================================
# GAS COMPOSITION CHART
# =========================================================
st.write("")
st.subheader("Syngas Composition Analysis")
fig = go.Figure(go.Bar(
    x=["H₂", "CO", "CO₂", "CH₄"],
    y=[h2_pct, co_pct, co2_pct, ch4_pct],
    text=[f"{h2_pct:.1f}%", f"{co_pct:.1f}%", f"{co2_pct:.1f}%", f"{ch4_pct:.1f}%"],
    textposition="auto",
    marker_color='#4dd6ff'
))
fig.update_layout(height=400, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="white"))
st.plotly_chart(fig, use_container_width=True)

# =========================================================
# OUTPUT TABLE
# =========================================================
st.subheader("Detailed Simulation Data")
results = pd.DataFrame({
    "Parameter": ["Hydrogen (H₂)", "Carbon Monoxide (CO)", "Carbon Dioxide (CO₂)", "Methane (CH₄)", "H₂/CO Ratio", "Syngas Flow"],
    "Value": [f"{h2_pct:.2f}%", f"{co_pct:.2f}%", f"{co2_pct:.2f}%", f"{ch4_pct:.2f}%", f"{ratio:.2f}", f"{syngas_flow:.0f} NL/s"]
})
st.dataframe(results, use_container_width=True)

# =========================================================
# AI RECOMMENDATION
# =========================================================
st.subheader("AI System Recommendations")
recommendation = ""
if ratio < 1: recommendation += "Increase steam ratio to improve hydrogen production. "
if temperature < 1100: recommendation += "Increase gasifier temperature for better carbon conversion. "
if ash > 10: recommendation += "High ash content may reduce gasification efficiency. "
if solar_share < 15: recommendation += "Increasing solar heat share can reduce CO₂ emissions."
if recommendation == "": recommendation = "System operating near optimum industrial gasification conditions."

st.success(recommendation)
st.caption("AI-based industrial gasification estimator inspired by solar-hybrid biomass gasification research.")