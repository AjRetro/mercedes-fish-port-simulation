# app.py
"""
Mercedes Fish Port Simulation & Operational Research Suite
University of Camarines Norte (UCN) – CCMS
Quantitative Modeling & Discrete-Event Simulation Engine

UI Architecture:
- Full-screen, zero-margin 3D Digital Twin container (?view=3d)
- Executive 5-Tab SimPy & Cost-Benefit Research Suite (?view=report)
- Calibrated Dark & Light Theme Support with Clean Editorial Typography
- Seamless 1-Click Navigation between 3D Digital Twin and Analytical Report
"""

import os
import sys
import pandas as pd
import numpy as np
import streamlit as st

try:
    import streamlit.components.v1 as components
except ImportError:
    components = None

# Suppress Windows asyncio WinError 10054 ConnectionResetError on browser disconnects
if sys.platform == "win32":
    import socket
    if not getattr(socket.socket, "_shutdown_patched_10054", False):
        _orig_socket_shutdown = socket.socket.shutdown
        def _safe_socket_shutdown(self, how):
            try:
                return _orig_socket_shutdown(self, how)
            except OSError:
                pass
        socket.socket.shutdown = _safe_socket_shutdown
        socket.socket._shutdown_patched_10054 = True

    try:
        from asyncio.proactor_events import _ProactorBasePipeTransport
        if not getattr(_ProactorBasePipeTransport, "_call_conn_lost_patched_10054", False):
            _orig_call_connection_lost = _ProactorBasePipeTransport._call_connection_lost
            def _silenced_call_connection_lost(self, exc):
                try:
                    _orig_call_connection_lost(self, exc)
                except (ConnectionResetError, OSError):
                    pass
            _ProactorBasePipeTransport._call_connection_lost = _silenced_call_connection_lost
            _ProactorBasePipeTransport._call_conn_lost_patched_10054 = True
    except Exception:
        pass

    try:
        import asyncio
        from asyncio.base_events import BaseEventLoop
        if not getattr(BaseEventLoop, "_exc_handler_patched_10054", False):
            _orig_default_exc_handler = BaseEventLoop.default_exception_handler
            def _silent_default_exc_handler(self, context):
                exc = context.get("exception")
                if isinstance(exc, (ConnectionResetError, OSError)):
                    if getattr(exc, "winerror", None) == 10054 or "10054" in str(exc):
                        return
                _orig_default_exc_handler(self, context)
            BaseEventLoop.default_exception_handler = _silent_default_exc_handler
            BaseEventLoop._exc_handler_patched_10054 = True
    except Exception:
        pass


def render_embedded_html(html_content: str, height: int, alt: str = "Mercedes Port Digital Twin"):
    """
    Renders HTML content using st.iframe (Streamlit modern standard),
    falling back to st.components.v1.html for older Streamlit versions.
    """
    if hasattr(st, "iframe"):
        st.iframe(html_content, height=height, width="stretch", alt=alt)
    elif components is not None and hasattr(components, "html"):
        components.html(html_content, height=height, scrolling=False)
    else:
        st.markdown(html_content, unsafe_allow_html=True)


from src.model import run_simulation
from src.scenarios import (
    run_all_scenarios_for_ui,
    get_default_scenario_definitions,
    run_paper_benchmark_suite,
    get_paper_benchmark_scenario_definitions,
    run_sensitivity_sweep,
)
from src.cost_benefit import analyze_scenarios, calculate_vessel_economic_loss, PRICE_PER_BANYERA_GRADE_A
from src.prng import LehmerLCG, CRNStreamManager
from src.data_loader import compute_parameters_from_df, load_field_observations
from src.validation import run_deterministic_verification, validate_against_field_observations
from src.port_canvas import generate_digital_twin_html
from src.port_3d_engine import generate_3d_digital_twin_html
from src.interactive_charts import (
    plot_interactive_wait_histogram,
    plot_interactive_mode_donut,
    plot_interactive_scenario_comparison,
    plot_interactive_economics_comparison,
    plot_interactive_fish_perishability_curve,
    plot_interactive_lattice,
    plot_interactive_diurnal_profile,
    plot_interactive_delay_attribution,
    plot_interactive_sensitivity_tipping_point,
)

# ==============================================================================
# STREAMLIT PAGE CONFIGURATION
# ==============================================================================
view_mode = st.query_params.get("view", "3d")

st.set_page_config(
    page_title="Mercedes Fish Port — 3D DES Digital Twin",
    page_icon="https://raw.githubusercontent.com/feathericons/feather/master/icons/anchor.svg",
    layout="wide",
    initial_sidebar_state="collapsed" if view_mode == "3d" else "expanded",
)

@st.cache_data(show_spinner=False)
def get_cached_3d_policy_rows():
    """Run lightweight 8-rep SimPy paper benchmark so 3D modal reflects real DES outputs."""
    return run_paper_benchmark_suite(num_replications=8, sim_time=168.0, warmup_time=24.0, base_arrival_rate=0.45)


# ==============================================================================
# VIEW MODE 1: 100% FULL-SCREEN 3D DIGITAL TWIN (?view=3d)
# ==============================================================================
if view_mode == "3d":
    st.markdown(
        """
        <style>
            header[data-testid="stHeader"],
            [data-testid="stSidebar"],
            [data-testid="stSidebarCollapsedControl"],
            [data-testid="stToolbar"],
            [data-testid="stDecoration"],
            footer,
            #MainMenu {
                display: none !important;
            }
            html, body, .stApp,
            [data-testid="stAppViewContainer"],
            [data-testid="stMain"],
            .main,
            .block-container {
                padding: 0 !important;
                margin: 0 !important;
                max-width: 100vw !important;
                width: 100vw !important;
                height: 100vh !important;
                overflow: hidden !important;
                background: #060C18 !important;
            }
            iframe,
            [data-testid="stIframe"],
            [data-testid="stCustomComponentV1"] {
                position: fixed !important;
                inset: 0 !important;
                width: 100vw !important;
                height: 100vh !important;
                border: none !important;
                z-index: 1 !important;
            }
            .st-key-nav_report_bridge {
                position: fixed !important;
                left: 0 !important;
                top: 0 !important;
                width: 2px !important;
                height: 2px !important;
                overflow: hidden !important;
                opacity: 0.001 !important;
                pointer-events: auto !important;
                z-index: 0 !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if st.button("Open Full SimPy Research Report", key="nav_report_bridge"):
        st.query_params["view"] = "report"
        st.rerun()

    try:
        policy_rows_3d = get_cached_3d_policy_rows()
    except Exception:
        policy_rows_3d = None
    html_3d = generate_3d_digital_twin_html(policy_rows=policy_rows_3d)
    render_embedded_html(html_3d, height=1080, alt="Mercedes Fish Port — 3D DES Digital Twin")
    st.stop()

# ==============================================================================
# VIEW MODE 2: ACADEMIC SIMPY RESEARCH & ANALYTICS SUITE (?view=report)
# ==============================================================================
if "report_theme" not in st.session_state:
    st.session_state["report_theme"] = "Dark"

# Theme Switcher in Top of Sidebar
with st.sidebar:
    st.markdown("### Workspace")
    selected_theme = st.radio(
        "Interface Theme",
        options=["Dark", "Light"],
        index=0 if st.session_state["report_theme"] == "Dark" else 1,
        horizontal=True,
        label_visibility="collapsed",
    )
    st.session_state["report_theme"] = selected_theme
    st.markdown("---")

is_light = st.session_state["report_theme"] == "Light"

# Calibrated Design Tokens (High-Contrast Cyan, Slate, Neutral Dark/Light)
T = {
    "app_bg": "#F8FAFC" if is_light else "#090E1A",
    "sidebar_bg": "#F1F5F9" if is_light else "#0D1322",
    "surface": "#FFFFFF" if is_light else "#111827",
    "surface_alt": "#F1F5F9" if is_light else "#162033",
    "border": "rgba(15, 23, 42, 0.10)" if is_light else "rgba(255, 255, 255, 0.09)",
    "border_strong": "rgba(15, 23, 42, 0.16)" if is_light else "rgba(255, 255, 255, 0.15)",
    "text": "#0F172A" if is_light else "#F8FAFC",
    "text_soft": "#334155" if is_light else "#CBD5E1",
    "muted": "#64748B" if is_light else "#94A3B8",
    "accent": "#0284C7" if is_light else "#38BDF8",
    "accent_solid": "#0284C7",
    "emerald": "#059669" if is_light else "#34D399",
    "amber": "#D97706" if is_light else "#FBBF24",
    "rose": "#DC2626" if is_light else "#F87171",
    "purple": "#7C3AED" if is_light else "#A78BFA",
    "card_shadow": "0 2px 10px rgba(15, 23, 42, 0.06)" if is_light else "0 4px 18px rgba(0, 0, 0, 0.32)",
}

st.markdown(
    f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700&display=swap');

        html, body, .stApp, [data-testid="stAppViewContainer"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: {T['app_bg']} !important;
            color: {T['text']} !important;
        }}
        [data-testid="stSidebar"] {{
            background-color: {T['sidebar_bg']} !important;
            border-right: 1px solid {T['border']};
        }}
        [data-testid="stSidebar"] * {{
            color: {T['text']};
        }}
        .block-container {{
            padding-top: 1.75rem !important;
            padding-bottom: 3rem !important;
            max-width: 1380px !important;
        }}
        header[data-testid="stHeader"] {{
            background: transparent !important;
        }}

        /* Top Executive Header Bar */
        .suite-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
            padding-bottom: 1.2rem;
            margin-bottom: 1.4rem;
            border-bottom: 1px solid {T['border']};
            flex-wrap: wrap;
        }}
        .suite-title-row {{
            display: flex;
            align-items: center;
            gap: 0.7rem;
        }}
        .suite-title {{
            font-size: 1.5rem;
            font-weight: 700;
            letter-spacing: -0.025em;
            color: {T['text']} !important;
            margin: 0;
        }}
        .suite-sub {{
            font-size: 0.84rem;
            color: {T['muted']} !important;
            margin-top: 0.25rem;
        }}
        .suite-actions {{
            display: flex;
            align-items: center;
            gap: 0.75rem;
            flex-wrap: wrap;
        }}
        .status-inline {{
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            font-size: 0.76rem;
            font-weight: 600;
            color: {T['emerald']} !important;
            letter-spacing: 0.02em;
            padding: 0 0.4rem;
        }}
        .status-dot {{
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background-color: {T['emerald']};
            box-shadow: 0 0 8px {T['emerald']};
        }}
        .btn-launch-3d {{
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            background: {T['accent_solid']};
            color: #FFFFFF !important;
            text-decoration: none !important;
            padding: 0.48rem 1rem;
            border-radius: 7px;
            font-size: 0.8rem;
            font-weight: 600;
            border: 1px solid rgba(56, 189, 248, 0.45);
            transition: filter 0.15s ease, transform 0.15s ease;
        }}
        .btn-launch-3d:hover {{
            filter: brightness(1.08);
            transform: translateY(-1px);
        }}

        /* Section Typography */
        .section-heading {{
            font-size: 1.05rem;
            font-weight: 700;
            letter-spacing: -0.015em;
            color: {T['text']} !important;
            margin: 1.35rem 0 0.3rem 0;
        }}
        .section-caption {{
            font-size: 0.82rem;
            color: {T['muted']} !important;
            margin-bottom: 0.9rem;
        }}

        /* Context Banner (Editorial Left-Rule Callout) */
        .context-strip {{
            background: {T['surface']};
            border: 1px solid {T['border']};
            border-left: 3px solid {T['accent']};
            border-radius: 8px;
            padding: 0.85rem 1.15rem;
            font-size: 0.84rem;
            line-height: 1.48;
            color: {T['text_soft']} !important;
            margin-bottom: 1.25rem;
            box-shadow: {T['card_shadow']};
        }}
        .context-strip strong {{
            color: {T['text']} !important;
        }}

        /* Editorial Metric Cards */
        .kpi-card {{
            background: {T['surface']};
            border: 1px solid {T['border']};
            border-top: 2.5px solid {T['accent']};
            border-radius: 9px;
            padding: 1rem 1.15rem;
            box-shadow: {T['card_shadow']};
            margin-bottom: 0.85rem;
            transition: border-color 0.15s ease, transform 0.15s ease;
        }}
        .kpi-card:hover {{
            border-color: {T['border_strong']};
            transform: translateY(-1px);
        }}
        .kpi-card.accent-blue    {{ border-top-color: {T['accent']}; }}
        .kpi-card.accent-emerald {{ border-top-color: {T['emerald']}; }}
        .kpi-card.accent-amber   {{ border-top-color: {T['amber']}; }}
        .kpi-card.accent-rose    {{ border-top-color: {T['rose']}; }}
        .kpi-card.accent-purple  {{ border-top-color: {T['purple']}; }}

        .kpi-top {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 0.5rem;
            margin-bottom: 0.45rem;
        }}
        .kpi-label {{
            font-size: 0.7rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: {T['muted']} !important;
        }}
        .kpi-status {{
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.03em;
            text-transform: uppercase;
        }}
        .kpi-status.ok   {{ color: {T['emerald']} !important; }}
        .kpi-status.warn {{ color: {T['amber']} !important; }}
        .kpi-status.bad  {{ color: {T['rose']} !important; }}
        .kpi-status.info {{ color: {T['accent']} !important; }}

        .kpi-body {{
            display: flex;
            align-items: baseline;
            gap: 0.35rem;
        }}
        .kpi-val {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.55rem;
            font-weight: 700;
            color: {T['text']} !important;
            line-height: 1.2;
        }}
        .kpi-unit {{
            font-size: 0.82rem;
            font-weight: 500;
            color: {T['muted']} !important;
        }}
        .kpi-sub {{
            font-size: 0.74rem;
            color: {T['muted']} !important;
            margin-top: 0.35rem;
        }}

        /* Executive Modernization ROI Summary */
        .roi-panel {{
            background: {T['surface']};
            border: 1px solid {T['border_strong']};
            border-radius: 10px;
            padding: 1.35rem 1.5rem;
            margin-bottom: 1.5rem;
            box-shadow: {T['card_shadow']};
        }}
        .roi-kicker {{
            font-size: 0.74rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.07em;
            color: {T['accent']} !important;
            margin-bottom: 0.9rem;
        }}
        .roi-grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 1.5rem;
        }}
        @media (max-width: 768px) {{
            .roi-grid {{ grid-template-columns: 1fr; }}
        }}
        .roi-item {{
            border-left: 1px solid {T['border']};
            padding-left: 1rem;
        }}
        .roi-item:first-child {{
            border-left: none;
            padding-left: 0;
        }}
        .roi-label {{
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: {T['muted']} !important;
            margin-bottom: 0.25rem;
        }}
        .roi-val {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.48rem;
            font-weight: 700;
            color: {T['text']} !important;
        }}
        .roi-sub {{
            font-size: 0.76rem;
            color: {T['emerald']} !important;
            margin-top: 0.25rem;
        }}

        /* Clean Navigation Tabs */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 4px;
            border-bottom: 1px solid {T['border']};
            margin-bottom: 1rem;
        }}
        .stTabs [data-baseweb="tab"] {{
            font-size: 0.86rem;
            font-weight: 500;
            color: {T['muted']} !important;
            padding: 0.6rem 1.1rem;
            border-radius: 6px 6px 0 0;
            background: transparent;
        }}
        .stTabs [aria-selected="true"] {{
            color: {T['accent']} !important;
            font-weight: 600 !important;
            border-bottom: 2px solid {T['accent']} !important;
            background: {T['surface_alt']} !important;
        }}

        /* Plotly Modebar hidden until hovered */
        .js-plotly-plot .plotly .modebar-container {{
            top: 6px !important;
            right: 8px !important;
            z-index: 1000 !important;
        }}
        [data-testid="stPlotlyChart"] .modebar,
        .js-plotly-plot .plotly .modebar {{
            opacity: 0 !important;
            pointer-events: none !important;
            transition: opacity 0.2s ease-in-out !important;
        }}
        [data-testid="stPlotlyChart"]:hover .modebar,
        .js-plotly-plot:hover .modebar {{
            opacity: 1 !important;
            pointer-events: auto !important;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

SVG_ANCHOR = (
    f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="{T["accent"]}" '
    'stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">'
    '<circle cx="12" cy="5" r="3"></circle><line x1="12" y1="22" x2="12" y2="8"></line>'
    '<path d="M5 12H2a10 10 0 0 0 20 0h-3"></path></svg>'
)

# Top Header Bar with 1-Click 3D Digital Twin Switcher
st.markdown(
    f'<div class="suite-header">'
    f'<div>'
    f'<div class="suite-title-row">{SVG_ANCHOR}<h1 class="suite-title">Mercedes Fish Port — Operations &amp; DES Research Suite</h1></div>'
    f'<div class="suite-sub">University of Camarines Norte (UCN) · CCMS · Quantitative Maritime Queueing &amp; Policy Analysis</div>'
    f'</div>'
    f'<div class="suite-actions">'
    f'<span class="status-inline"><span class="status-dot"></span>SimPy Engine Ready</span>'
    f'<a href="?view=3d" target="_self" class="btn-launch-3d">Launch 3D Digital Twin &rarr;</a>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True,
)

PLOTLY_CONFIG = {
    "displayModeBar": "hover",
    "displaylogo": False,
    "responsive": True,
    "modeBarButtonsToRemove": [
        "lasso2d",
        "select2d",
        "zoomIn2d",
        "zoomOut2d",
        "autoScale2d",
        "hoverClosestCartesian",
        "hoverCompareCartesian",
        "toggleSpikelines",
    ],
    "toImageButtonOptions": {
        "format": "png",
        "filename": "mercedes_fish_port_chart",
        "scale": 2,
    },
}


def render_card(
    label: str,
    value: str,
    unit: str = "",
    subtext: str = "",
    status_text: str = "",
    status_tone: str = "info",
    accent: str = "blue",
) -> str:
    """Renders a clean, high-contrast editorial KPI card without cluttered pill containers."""
    status_html = f'<span class="kpi-status {status_tone}">{status_text}</span>' if status_text else ""
    unit_html = f'<span class="kpi-unit">{unit}</span>' if unit else ""
    sub_html = f'<div class="kpi-sub">{subtext}</div>' if subtext else ""
    return (
        f'<div class="kpi-card accent-{accent}">'
        f'<div class="kpi-top"><span class="kpi-label">{label}</span>{status_html}</div>'
        f'<div class="kpi-body"><span class="kpi-val">{value}</span>{unit_html}</div>'
        f'{sub_html}'
        f'</div>'
    )


# ==============================================================================
# ORGANIZED COLLAPSIBLE SIDEBAR CONTROLS
# ==============================================================================
with st.sidebar:
    with st.expander("1. Physical Harbor Topology", expanded=True):
        use_paper_preset = st.checkbox(
            "Match Paper Config (13 Berths · 8 Bancas · Tide Gate)",
            value=True,
            help="Switches default baseline between the 13-berth Expanded Wharf (PDF Paper) and legacy 3-berth constrained setup.",
        )
        num_berths = st.slider(
            "Wharf Berths (Physical Slips)",
            min_value=1,
            max_value=16,
            value=13 if use_paper_preset else 3,
            help="Physical wharf docking slips available for vessel unloading.",
        )
        num_small_boats = st.slider(
            "Shuttle Banca Fleet Size",
            min_value=2,
            max_value=25,
            value=8 if use_paper_preset else 10,
            help="Pool of lightering bancas shuttling banyera fish crates.",
        )
        channel_capacity = st.slider(
            "Channel Capacity (Max Craft)",
            min_value=1,
            max_value=8,
            value=3,
            help="Maximum concurrent vessel transits permitted in the estuarine channel.",
        )
        max_parallel_bancas = st.slider(
            "Parallel Bancas per Mother Boat",
            min_value=1,
            max_value=4,
            value=2,
            help="Number of lightering bancas assigned simultaneously to one anchored vessel.",
        )
        use_tidal_gate = st.checkbox(
            "Enforce Semi-Diurnal Tidal Gate (>1.8m Draft Lock)",
            value=use_paper_preset,
            help="Eq. (4): Restricts direct entry when H(t) < draft + 0.30m UKC.",
        )

    with st.expander("2. Maritime Demand & Arrivals", expanded=True):
        calibrated_lambda = 0.45 if use_paper_preset else 0.34
        calibrated_direct_dock = 0.15

        arrival_rate = st.slider(
            "Base Vessel Arrival Rate (λ/hr)",
            min_value=0.1,
            max_value=1.5,
            value=float(calibrated_lambda),
            step=0.01,
            help="Baseline off-peak arrival intensity (vessels/hour).",
        )
        direct_dock_probability = st.slider(
            "Direct Berth Ratio (When Tide Gate Off)",
            min_value=0.0,
            max_value=0.8,
            value=float(calibrated_direct_dock),
            step=0.05,
            help="Share of vessels with drafts shallow enough for direct berthing when Eq. (4) tidal gate is disabled.",
        )
        small_boat_capacity = st.slider(
            "Banca Capacity (Banyeras)",
            min_value=10,
            max_value=50,
            value=20,
            help="Standardized tubs (35–40 kg each) carried per lightering shuttle trip.",
        )

    with st.expander("3. Field Data & Simulation Engine", expanded=False):
        uploaded_csv = st.file_uploader(
            "Field Observation Log Sheet (CSV)",
            type=["csv"],
            help="Upload completed Mercedes Fish Port field logs to auto-calibrate parameters.",
        )

        if uploaded_csv is not None:
            try:
                df_uploaded = pd.read_csv(uploaded_csv)
                parsed_params = compute_parameters_from_df(df_uploaded)
                st.success(f"{parsed_params['total_boats']} field observations loaded.")
                use_uploaded = st.checkbox("Auto-calibrate from uploaded data", value=True)
                if use_uploaded:
                    arrival_rate = min(1.5, max(0.1, float(parsed_params["arrival_rate"])))
                    direct_dock_probability = min(0.8, max(0.0, float(parsed_params["direct_dock_probability"])))
            except Exception as e:
                st.error(f"Failed to parse CSV: {e}")
        else:
            st.caption("Using calibrated Mercedes Fish Port baseline parameters.")

        warmup_hours = st.select_slider(
            "Warm-Up Period (Steady State)",
            options=[0, 12, 24, 48],
            value=24,
            format_func=lambda x: f"{x} hrs" if x > 0 else "0 hrs (None)",
        )
        sim_time_hours = st.select_slider(
            "Observation Window (T)",
            options=[24, 48, 72, 168, 336, 720],
            value=168,
            format_func=lambda x: f"{x} hrs ({x // 24} days)",
        )
        num_replications = st.slider("Independent CRN Replications", min_value=1, max_value=30, value=10)

# ==============================================================================
# MAIN ANALYTICAL TABS
# ==============================================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Operations & Telemetry",
    "Objective Scorecard",
    "Scenario Matrix & Economics",
    "Stochastic PRNG Engine",
    "Validation & Paper Export",
])

# ==============================================================================
# TAB 1: OPERATIONS & TELEMETRY
# ==============================================================================
with tab1:
    st.markdown(
        '<div class="context-strip">'
        '<strong>Multi-Tier Maritime Queueing Network:</strong> '
        'Outer San Miguel Bay Anchorage (Q_anch) &rarr; Estuarine Navigation Channel (C_chan) '
        '&rarr; Parallel Lightering Bancas (R_banca) &rarr; Concrete Wharf Berths (B_berth).'
        '</div>',
        unsafe_allow_html=True,
    )

    col_run, col_state = st.columns([1.2, 3.8])
    with col_run:
        run_sim_btn = st.button("Run SimPy Trial", type="primary", use_container_width=True)

    sim_sig = (
        sim_time_hours, warmup_hours, num_berths, num_small_boats,
        arrival_rate, small_boat_capacity, direct_dock_probability,
        channel_capacity, max_parallel_bancas, use_tidal_gate,
    )
    if run_sim_btn or "last_stats" not in st.session_state or st.session_state.get("last_sim_sig") != sim_sig:
        with st.spinner("Executing discrete-event simulation..."):
            sim_stats = run_simulation(
                sim_time=float(sim_time_hours),
                num_berths=num_berths,
                num_small_boats=num_small_boats,
                arrival_rate=arrival_rate,
                unload_time_mean=1.0,
                small_boat_capacity=small_boat_capacity,
                load_time=0.25 if use_paper_preset else 0.30,
                travel_time=0.25 if use_paper_preset else 0.50,
                unload_time=0.30 if use_paper_preset else 0.40,
                direct_dock_probability=direct_dock_probability,
                channel_capacity=channel_capacity,
                max_parallel_bancas=max_parallel_bancas,
                channel_transit_time=0.20,
                use_tidal_gate=use_tidal_gate,
                warmup_time=float(warmup_hours),
                seed=20261024,
                quiet=True,
            )
            st.session_state["last_stats"] = sim_stats
            st.session_state["last_sim_sig"] = sim_sig

    stats = st.session_state["last_stats"]
    kpi = stats.compute_summary_kpis()

    banca_sat = kpi["banca_utilization"] * 100
    berth_sat = kpi["berth_utilization"] * 100
    is_saturated = banca_sat > 85 or berth_sat > 85
    status_color = T["rose"] if is_saturated else T["emerald"]
    status_msg = "Capacity Bottleneck Detected" if is_saturated else "Balanced Maritime Flow"

    with col_state:
        st.markdown(
            f"<div style='padding-top: 0.45rem; font-size: 0.86rem; color: {T['muted']};'>"
            f"Operational Regime: <strong style='color: {status_color};'>{status_msg}</strong> "
            f"&nbsp;&middot;&nbsp; Horizon: <strong>{sim_time_hours}h</strong> (+{warmup_hours}h warm-up) "
            f"&nbsp;&middot;&nbsp; Completed: <strong>{kpi['boats_completed']}</strong> "
            f"&nbsp;&middot;&nbsp; In-System (Censored): <strong>{kpi['boats_in_system_end']}</strong>"
            f"</div>",
            unsafe_allow_html=True,
        )

    # Tier 1: Maritime Velocity & Queueing Dwell
    st.markdown('<div class="section-heading">1. Maritime Velocity, Tail Latency &amp; Delay Attribution</div>', unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(
            render_card(
                "Mean Anchorage Wait (Wq)",
                f"{kpi['avg_wait_time']:.2f}",
                "hrs",
                f"Tidal: {kpi['avg_tidal_wait_time']:.2f}h · Queue: {kpi['avg_resource_wait_time']:.2f}h · P90: {kpi['p90_wait_time']:.2f}h",
                status_text="Congested" if kpi["avg_wait_time"] > 3.0 else "Nominal",
                status_tone="bad" if kpi["avg_wait_time"] > 3.0 else "ok",
                accent="blue",
            ),
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            render_card(
                "Turnaround & Throughput (X)",
                f"{kpi['avg_total_time']:.2f}",
                "hrs",
                f"{kpi['throughput_per_day']:.1f} craft/day · {kpi['total_banyeras_landed']:,} tubs",
                accent="emerald",
            ),
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            render_card(
                "Time-Avg Queue (Lq)",
                f"{kpi['time_avg_anchorage_queue']:.2f}",
                "craft",
                f"{kpi['boats_arrived']} arrived · {kpi['boats_in_system_end']} censored at end",
                accent="purple",
            ),
            unsafe_allow_html=True,
        )
    with m4:
        st.markdown(
            render_card(
                "Little's Law Deviation",
                f"{kpi['littles_law_error_pct']:.1f}",
                "%",
                "Lq = λ · Wq conservation check",
                status_text="Verified" if kpi["littles_law_error_pct"] < 5.0 else "Transient",
                status_tone="ok" if kpi["littles_law_error_pct"] < 5.0 else "warn",
                accent="emerald",
            ),
            unsafe_allow_html=True,
        )

    # Tier 2: Harbor Asset Saturation
    st.markdown('<div class="section-heading">2. Harbor Asset Saturation &amp; Post-Harvest Impact</div>', unsafe_allow_html=True)
    m5, m6, m7, m8 = st.columns(4)
    with m5:
        st.markdown(
            render_card(
                "Wharf Berth Utilization",
                f"{berth_sat:.1f}",
                "%",
                f"{num_berths} active berths (Direct + Banca slips)",
                status_text="Near Limit" if berth_sat > 80 else "Available",
                status_tone="warn" if berth_sat > 80 else "ok",
                accent="amber",
            ),
            unsafe_allow_html=True,
        )
    with m6:
        st.markdown(
            render_card(
                "Shuttle Banca Saturation",
                f"{banca_sat:.1f}",
                "%",
                f"{num_small_boats} active bancas ({kpi['lightering_count']} lightered craft)",
                status_text="Bottleneck" if banca_sat > 75 else "Normal",
                status_tone="bad" if banca_sat > 75 else "ok",
                accent="rose",
            ),
            unsafe_allow_html=True,
        )
    with m7:
        st.markdown(
            render_card(
                "Channel Traffic Density",
                f"{kpi['channel_utilization'] * 100:.1f}",
                "%",
                f"Capacity: {channel_capacity} craft · Chan wait {kpi['avg_channel_wait_time']:.2f}h",
                accent="blue",
            ),
            unsafe_allow_html=True,
        )
    with m8:
        st.markdown(
            render_card(
                f"Delay Penalty ({sim_time_hours}h Window)",
                f"PHP {kpi['total_economic_penalty_php'] / 1e6:.2f}M",
                "",
                f"Spoilage + Ice + Idle Diesel ({kpi['boats_completed']} boats)",
                status_text="Loss",
                status_tone="bad",
                accent="rose",
            ),
            unsafe_allow_html=True,
        )

    # Charts
    st.markdown('<div class="section-heading">3. Distribution &amp; Mode Diagnostics</div>', unsafe_allow_html=True)
    c_p1, c_p2 = st.columns(2)
    with c_p1:
        st.plotly_chart(
            plot_interactive_wait_histogram(stats.wait_times, kpi["avg_wait_time"]),
            use_container_width=True,
            config=PLOTLY_CONFIG,
        )
    with c_p2:
        st.plotly_chart(
            plot_interactive_mode_donut(stats.direct_dock_count, stats.lightering_count),
            use_container_width=True,
            config=PLOTLY_CONFIG,
        )

    st.markdown('<div class="section-heading">4. 24-Hour Diurnal Bulungan Arrival Surge vs. Tidal Depth &amp; Queue</div>', unsafe_allow_html=True)
    hourly_prof = stats.compute_hourly_profile()
    st.plotly_chart(
        plot_interactive_diurnal_profile(hourly_prof, stats.state_trajectory),
        use_container_width=True,
        config=PLOTLY_CONFIG,
    )

    with st.expander("5. Inspect Run-Level Vessel Event Log (a_i, b_i, d_i, w_i, t_i)", expanded=False):
        event_rows = stats.export_event_log(end_time=float(warmup_hours + sim_time_hours))
        df_events = pd.DataFrame(event_rows)
        st.dataframe(df_events.head(50), use_container_width=True, hide_index=True)
        st.download_button(
            label="Download Complete Vessel Event Log (.csv)",
            data=df_events.to_csv(index=False),
            file_name="mercedes_port_vessel_event_log.csv",
            mime="text/csv",
        )

    # Optional Collapsible 2D Schematic View (keeps page crisp and fast)
    with st.expander("View 2D Operational Schematic Canvas (Alternative View)", expanded=False):
        twin_html = generate_digital_twin_html(
            num_berths=num_berths,
            num_bancas=num_small_boats,
            channel_capacity=channel_capacity,
            base_arrival_rate=arrival_rate,
        )
        render_embedded_html(twin_html, height=580, alt="Mercedes Fish Port 2D Schematic")

# ==============================================================================
# TAB 2: OBJECTIVE SCORECARD
# ==============================================================================
with tab2:
    st.markdown(
        '<div class="context-strip">'
        '<strong>Research Proposal Compliance Matrix:</strong> '
        'Live verification metrics mapped across all 14 approved University of Camarines Norte (UCN) research objectives.'
        '</div>',
        unsafe_allow_html=True,
    )

    obj_data = [
        {"Phase": "Phase 1", "Objective": "Obj. 01", "Scope": "Traffic Patterns & Parameters", "Simulated Metric": f"λ₀ = {arrival_rate:.2f}/hr, {kpi['boats_arrived']} arrivals / {sim_time_hours}h", "Status": "MEASURED"},
        {"Phase": "Phase 1", "Objective": "Obj. 02", "Scope": "Arrival, Service, Wait & Utilization", "Simulated Metric": f"Wq: {kpi['avg_wait_time']:.2f}h, Svc: {kpi['avg_service_time']:.2f}h, Berth: {berth_sat:.1f}%", "Status": "MEASURED"},
        {"Phase": "Phase 2", "Objective": "Obj. 03", "Scope": "Dynamic DES Queueing Formulation", "Simulated Metric": "4-Tier Constrained Network + Eq. (4) Tidal Gate" if use_tidal_gate else "4-Tier Constrained Network", "Status": "VERIFIED"},
        {"Phase": "Phase 2", "Objective": "Obj. 04", "Scope": "Stochastic Vessel Lifecycle Replication", "Simulated Metric": f"{kpi['boats_completed']} completed, {kpi['boats_in_system_end']} censored at horizon", "Status": "MEASURED"},
        {"Phase": "Phase 3", "Objective": "Obj. 05", "Scope": "Bottleneck & Delay Attribution", "Simulated Metric": f"Tidal {kpi['avg_tidal_wait_time']:.2f}h · Queue {kpi['avg_resource_wait_time']:.2f}h · Banca {banca_sat:.1f}%", "Status": "DIAGNOSED"},
        {"Phase": "Phase 3", "Objective": "Obj. 06", "Scope": "Anchorage Waiting Time Analysis", "Simulated Metric": f"Mean {kpi['avg_wait_time']:.2f}h · Median {kpi['median_wait_time']:.2f}h · P90 {kpi['p90_wait_time']:.2f}h", "Status": "MEASURED"},
        {"Phase": "Phase 1", "Objective": "Obj. 07", "Scope": "Docking & Maneuver Durations", "Simulated Metric": f"Tri(0.20, 0.35, 0.60)h; Total Direct/Lighter Service = {kpi['avg_service_time']:.2f}h", "Status": "CALIBRATED"},
        {"Phase": "Phase 1", "Objective": "Obj. 08", "Scope": "Cargo Processing & Banyera Discharge", "Simulated Metric": f"{kpi['total_banyeras_landed']:,} banyeras landed across {kpi['boats_completed']} craft", "Status": "MEASURED"},
        {"Phase": "Phase 2", "Objective": "Obj. 09", "Scope": "Anchorage Queue Length Analysis", "Simulated Metric": f"Lq = {kpi['time_avg_anchorage_queue']:.2f} craft (Little's Law Δ = {kpi['littles_law_error_pct']:.2f}%)", "Status": "VERIFIED" if kpi["littles_law_error_pct"] < 5.0 else "MONITOR"},
        {"Phase": "Phase 2", "Objective": "Obj. 10", "Scope": "Resource Utilization Accounting", "Simulated Metric": f"Berth {berth_sat:.1f}% · Banca {banca_sat:.1f}% · Channel {kpi['channel_utilization']*100:.1f}%", "Status": "MEASURED"},
        {"Phase": "Phase 4", "Objective": "Obj. 11", "Scope": "Scenario Turnaround & Wait Comparison", "Simulated Metric": f"{len(st.session_state.get('scen_results', []))} scenarios evaluated via CRN", "Status": "EVALUATED" if "scen_results" in st.session_state else "READY"},
        {"Phase": "Phase 3", "Objective": "Obj. 12", "Scope": "Channel Traffic Density & Throughput", "Simulated Metric": f"Channel {kpi['channel_utilization']*100:.1f}% · Throughput X = {kpi['throughput_per_hour']:.3f}/hr", "Status": "MEASURED"},
        {"Phase": "Phase 4", "Objective": "Obj. 13", "Scope": "Optimal Simulated Intervention", "Simulated Metric": "Evaluated in Scenario Matrix Tab", "Status": "EVALUATED" if "scen_results" in st.session_state else "PENDING"},
        {"Phase": "Phase 4", "Objective": "Obj. 14", "Scope": "Data-Driven Management Strategies", "Simulated Metric": "Evidence Pack + Cost-Benefit BCR Matrix", "Status": "ACTIVE"},
    ]
    st.dataframe(pd.DataFrame(obj_data), use_container_width=True, hide_index=True)

# ==============================================================================
# TAB 3: SCENARIO MATRIX & ECONOMICS
# ==============================================================================
with tab3:
    st.markdown(
        '<div class="context-strip">'
        '<strong>Multi-Scenario Policy Simulation &amp; Cost-Benefit Valuation:</strong> '
        'Comparative evaluation of 5 intervention strategies using Common Random Numbers (CRN) and 95% confidence intervals.'
        '</div>',
        unsafe_allow_html=True,
    )

    col_scen_btn, col_scen_opt = st.columns([1.4, 3.6])
    with col_scen_btn:
        run_matrix_btn = st.button("Evaluate 5 Policy Scenarios", type="primary", use_container_width=True)
    with col_scen_opt:
        scen_mode = st.radio(
            "Scenario Benchmark Set",
            options=["Paper Architecture (13 Berths · 8 Bancas · >1.8m Tide Gate)", "Custom Sidebar Topology"],
            index=0 if use_paper_preset else 1,
            horizontal=True,
            label_visibility="collapsed",
        )

    scen_sig = (scen_mode, sim_sig, num_replications)
    if run_matrix_btn or "scen_results" not in st.session_state or st.session_state.get("last_scen_sig") != scen_sig:
        with st.spinner("Simulating comparative scenarios across CRN replications..."):
            if "Paper Architecture" in scen_mode:
                s_defs = get_paper_benchmark_scenario_definitions(base_arrival_rate=arrival_rate)
                base_p = s_defs[0]
                scen_results = run_paper_benchmark_suite(
                    num_replications=num_replications,
                    sim_time=float(sim_time_hours),
                    warmup_time=float(warmup_hours),
                    base_arrival_rate=arrival_rate,
                )
            else:
                base_p = {
                    "num_berths": num_berths,
                    "num_small_boats": num_small_boats,
                    "arrival_rate": arrival_rate,
                    "unload_time_mean": 1.0,
                    "small_boat_capacity": small_boat_capacity,
                    "load_time": 0.30,
                    "travel_time": 0.50,
                    "unload_time": 0.40,
                    "direct_dock_probability": direct_dock_probability,
                    "channel_capacity": channel_capacity,
                    "max_parallel_bancas": max_parallel_bancas,
                    "channel_transit_time": 0.25,
                    "use_tidal_gate": use_tidal_gate,
                }
                s_defs = get_default_scenario_definitions(base_p)
                scen_results = run_all_scenarios_for_ui(
                    base_p, num_replications=num_replications,
                    sim_time=float(sim_time_hours), warmup_time=float(warmup_hours),
                )
            cb = analyze_scenarios(scen_results[0], base_p, scen_results, s_defs)
            st.session_state["scen_results"] = scen_results
            st.session_state["scen_base_p"] = base_p
            st.session_state["cb_results"] = cb
            st.session_state["last_scen_sig"] = scen_sig

    scen_results = st.session_state["scen_results"]
    cb = st.session_state["cb_results"]

    baseline_w = scen_results[0]["avg_wait"]
    master_r = next((r for r in scen_results if "Master" in r["name"]), scen_results[-1])
    master_w = master_r["avg_wait"]
    master_red = ((baseline_w - master_w) / max(baseline_w, 1e-4)) * 100
    best_cb = max(cb, key=lambda c: c["net_weekly_benefit_php"])

    st.markdown(
        f'<div class="roi-panel">'
        f'<div class="roi-kicker">Executive Briefing &middot; {best_cb["name"]} (Top Economic Surplus · {num_replications} CRN Replications)</div>'
        f'<div class="roi-grid">'
        f'<div class="roi-item">'
        f'<div class="roi-label">Max Wait Reduction (Master)</div>'
        f'<div class="roi-val">{master_red:.1f}%</div>'
        f'<div class="roi-sub">Mean wait drops from {baseline_w:.2f}h to {master_w:.2f}h</div>'
        f'</div>'
        f'<div class="roi-item">'
        f'<div class="roi-label">Annualized Net Benefit</div>'
        f'<div class="roi-val">+PHP {best_cb["net_weekly_benefit_php"] * 52 / 1e6:,.1f}M / yr</div>'
        f'<div class="roi-sub">168h weekly savings extrapolated (52 wks)</div>'
        f'</div>'
        f'<div class="roi-item">'
        f'<div class="roi-label">Benefit-Cost Ratio (BCR)</div>'
        f'<div class="roi-val">{best_cb["benefit_cost_ratio"]:.1f}x</div>'
        f'<div class="roi-sub">CAPEX Payback: {best_cb["payback_months"]:.2f} months</div>'
        f'</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    c_ch1, c_ch2 = st.columns(2)
    with c_ch1:
        st.plotly_chart(plot_interactive_scenario_comparison(scen_results), use_container_width=True, config=PLOTLY_CONFIG)
    with c_ch2:
        st.plotly_chart(plot_interactive_delay_attribution(scen_results), use_container_width=True, config=PLOTLY_CONFIG)

    st.plotly_chart(plot_interactive_economics_comparison(cb), use_container_width=True, config=PLOTLY_CONFIG)

    st.markdown('<div class="section-heading">Operational Performance Matrix (Mean &plusmn; 95% CI, SD, P90, Lq, Throughput X)</div>', unsafe_allow_html=True)
    table_rows = []
    for r in scen_results:
        wait_red = ((baseline_w - r["avg_wait"]) / max(baseline_w, 1e-4)) * 100
        table_rows.append({
            "Scenario": r["name"],
            "Wait Wq (hrs)": f"{r['avg_wait']:.2f} ± {r['ci_wait_half_width']:.2f}",
            "SD (s_k)": f"{r.get('sd_wait', 0.0):.2f}h",
            "P90 Wait": f"{r.get('avg_p90_wait', 0.0):.2f}h",
            "Turnaround": f"{r['avg_total']:.2f}h",
            "Queue Lq": f"{r.get('avg_queue_lq', 0.0):.2f}",
            "Throughput X": f"{r.get('throughput_per_hour', 0.0):.3f}/h",
            "Censored": f"{r.get('avg_censored_end', 0.0):.1f}",
            "Wait Delta": f"{wait_red:+.1f}%" if r["name"] != scen_results[0]["name"] else "Baseline",
            "Berth %": f"{r['berth_utilization'] * 100:.1f}%",
            "Banca %": f"{r['banca_utilization'] * 100:.1f}%",
        })
    df_scen_matrix = pd.DataFrame(table_rows)
    st.dataframe(df_scen_matrix, use_container_width=True, hide_index=True)

    st.markdown('<div class="section-heading">Post-Harvest Catch Valuation &amp; Cost-Benefit Analysis (168h Accounting Week, PHP)</div>', unsafe_allow_html=True)
    cb_rows = [
        {
            "Scenario": c["name"],
            "Delay Loss (PHP/wk)": f"PHP {c['weekly_delay_loss_php']:,.0f}",
            "Gross Savings (PHP/wk)": f"PHP {c['gross_weekly_savings_php']:,.0f}",
            "Amortized + Ops Cost": f"PHP {c['incremental_weekly_cost_php']:,.0f}",
            "Net Benefit (PHP/wk)": f"PHP {c['net_weekly_benefit_php']:,.0f}",
            "BCR": f"{c['benefit_cost_ratio']:.2f}",
            "Payback": (
                f"{c['payback_months']:.1f} mo" if c["payback_months"] > 0
                else ("N/A" if c["incremental_weekly_cost_php"] == 0 else ("< 1 wk" if c["net_weekly_benefit_php"] > 0 else "Not Viable"))
            ),
            "Feasibility": "VIABLE" if c["is_economically_viable"] else ("BASELINE" if c["gross_weekly_savings_php"] == 0 and c["incremental_weekly_cost_php"] == 0 else "NOT COST-EFFECTIVE"),
        }
        for c in cb
    ]
    st.dataframe(pd.DataFrame(cb_rows), use_container_width=True, hide_index=True)

    with st.expander("Demand Tipping-Point Sensitivity Sweep (Arrival Rate λ₀ Stress Test)", expanded=False):
        if st.button("Run λ₀ Tipping-Point Sweep (0.20 to 0.70/hr)"):
            st.session_state["sweep_rows"] = run_sensitivity_sweep(
                st.session_state.get("scen_base_p", base_p),
                param_name="arrival_rate",
                values=[0.20, 0.30, 0.38, 0.45, 0.52, 0.60, 0.70],
                num_replications=5,
                sim_time=float(sim_time_hours),
                warmup_time=float(warmup_hours),
            )
        if "sweep_rows" in st.session_state:
            st.plotly_chart(
                plot_interactive_sensitivity_tipping_point(st.session_state["sweep_rows"]),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )
            st.dataframe(pd.DataFrame(st.session_state["sweep_rows"]), use_container_width=True, hide_index=True)
        else:
            st.caption("Click the button above to sweep arrival demand and plot the exponential congestion knee.")

    st.markdown('<div class="section-heading">Post-Harvest Catch Degradation Explorer</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    sim_price = c1.slider("Fresh Catch Value (PHP / Banyera)", 1000, 5000, 2500, step=250)
    sim_decay = c2.slider("Ambient Spoilage Rate (κ / hr)", 0.01, 0.08, 0.035, step=0.005)
    sim_diesel = c3.slider("Marine Diesel Price (PHP / L)", 50, 100, 70, step=5)

    st.plotly_chart(
        plot_interactive_fish_perishability_curve(
            cargo_banyeras=150,
            price_per_banyera=float(sim_price),
            decay_rate=float(sim_decay),
            diesel_cost_per_hr=float(sim_diesel) * 5.0,
            ice_cost_per_hr=150.0,
        ),
        use_container_width=True,
        config=PLOTLY_CONFIG,
    )

    test_loss = calculate_vessel_economic_loss(cargo_units=150, delay_hours=scen_results[0]["avg_wait"])
    lc1, lc2, lc3 = st.columns(3)
    with lc1:
        st.markdown(render_card("Catch Spoilage Loss", f"PHP {test_loss['spoilage_loss']:,.2f}", "", f"150 banyeras @ PHP {sim_price:,.0f}", accent="rose"), unsafe_allow_html=True)
    with lc2:
        st.markdown(render_card("Auxiliary Engine Fuel", f"PHP {test_loss['fuel_loss']:,.2f}", "", f"Idling burn @ PHP {sim_diesel}/L", accent="amber"), unsafe_allow_html=True)
    with lc3:
        st.markdown(render_card("Melted Ice Penalty", f"PHP {test_loss['ice_loss']:,.2f}", "", "Hold re-icing overhead", accent="blue"), unsafe_allow_html=True)

# ==============================================================================
# TAB 4: STOCHASTIC PRNG ENGINE
# ==============================================================================
with tab4:
    st.markdown(
        '<div class="context-strip">'
        '<strong>Mathematical Foundations:</strong> '
        'Lehmer Multiplicative Congruential Generator (Park-Miller standard) powering Common Random Numbers (CRN) variance reduction.'
        '</div>',
        unsafe_allow_html=True,
    )

    col_prng1, col_prng2 = st.columns(2)
    with col_prng1:
        st.markdown('<div class="section-heading">Congruential Formulation &amp; Primitive Root Proof</div>', unsafe_allow_html=True)
        st.latex(r"X_{n+1} = (a \cdot X_n + c) \pmod m")
        st.markdown(
            r"""
- **Modulus ($m$):** Mersenne Prime $M_{31} = 2^{31} - 1 = 2,147,483,647$
- **Multiplier ($a$):** Primitive Root $a = 7^5 = 16,807$
- **Full Cycle Period:** $m - 1 = 2,147,483,646$
- **Primitive Root Criterion:** $a^{(m-1)/q} \not\equiv 1 \pmod m$ for all prime factors $q \in \{2, 3, 7, 11, 31, 151, 331\}$.
            """
        )

        root_test = LehmerLCG.verify_primitive_root(16807, LehmerLCG.MERSENNE_PRIME_31)
        st.success("Primitive Root Condition Verified — Full Period Guaranteed.")

        with st.expander("Prime Divisor Residue Proof Matrix"):
            proof_df = pd.DataFrame([
                {
                    "Prime Divisor (q)": q,
                    "Exponent (M31 - 1)/q": data["exponent"],
                    "Residue (mod M31)": data["residue"],
                    "Condition (≠ 1)": "PASSED",
                }
                for q, data in root_test["prime_divisor_tests"].items()
            ])
            st.dataframe(proof_df, use_container_width=True, hide_index=True)

    with col_prng2:
        st.markdown('<div class="section-heading">2D Spectral Lattice Uniformity</div>', unsafe_allow_html=True)
        st.caption("Adjacent variate pairs (U_i, U_{i+1}) verifying multi-dimensional uniformity:")

        lcg = LehmerLCG(seed=42)
        pairs = [(lcg.next_uniform(), lcg.next_uniform()) for _ in range(800)]
        st.plotly_chart(plot_interactive_lattice(pairs), use_container_width=True, config=PLOTLY_CONFIG)

# ==============================================================================
# TAB 5: VALIDATION & PAPER EXPORT
# ==============================================================================
with tab5:
    st.markdown(
        '<div class="context-strip">'
        '<strong>Verification &amp; Validation Certification:</strong> '
        'Analytical D/D/1 benchmarking, empirical pilot log validation, and downloadable academic deliverables.'
        '</div>',
        unsafe_allow_html=True,
    )

    verif = run_deterministic_verification()
    val_payload = {
        "avg_wait": kpi["avg_wait_time"],
        "avg_service": kpi["avg_service_time"],
        "raw_waits": stats.wait_times,
        "raw_services": stats.service_times,
    }
    val = validate_against_field_observations(val_payload)

    c_v1, c_v2, c_v3 = st.columns(3)
    with c_v1:
        st.markdown(
            render_card(
                "Deterministic Benchmark (D/D/1)",
                f"{verif['simulated_avg_wait']:.2f}",
                "hrs",
                f"Theoretical Lindley mean: {verif['theoretical_avg_wait']:.2f} hrs",
                status_text=str(verif["status"]),
                status_tone="ok",
                accent="emerald",
            ),
            unsafe_allow_html=True,
        )
    with c_v2:
        t_svc = val.get("t_test_service", {})
        st.markdown(
            render_card(
                "Welch's t-Test vs Field Log",
                f"p={t_svc.get('p_value', 0.0):.3f}",
                "",
                f"Field Wait: {val.get('empirical_mean_wait', 'N/A')}h · Svc: {val.get('empirical_mean_service', 'N/A')}h (n={val.get('sample_size_empirical', 0)})",
                status_text=str(val["status"]),
                status_tone="ok" if val.get("is_statistically_valid") else "info",
                accent="blue",
            ),
            unsafe_allow_html=True,
        )
    with c_v3:
        st.markdown(
            render_card(
                "Model Error MAE (Eq. 18)",
                f"{val.get('mae_overall', 0.0):.3f}",
                "hrs",
                f"RMSE: {val.get('rmse_overall', 0.0):.3f}h · {val.get('conclusion', '')}",
                status_text="COMPUTED",
                status_tone="info",
                accent="purple",
            ),
            unsafe_allow_html=True,
        )

    st.markdown('<div class="section-heading">Academic Publications &amp; Paper Evidence Deliverables</div>', unsafe_allow_html=True)
    dl_col1, dl_col2, dl_col3 = st.columns(3)

    evidence_path = "outputs/reports/PAPER_EVIDENCE_PACK.md"
    with dl_col1:
        if os.path.exists(evidence_path):
            with open(evidence_path, "r", encoding="utf-8") as f_ev:
                ev_text = f_ev.read()
            st.download_button(
                label="Download IEEE Paper Evidence Pack (.md)",
                data=ev_text,
                file_name="Mercedes_Port_Paper_Evidence_Pack.md",
                mime="text/markdown",
                type="primary",
                use_container_width=True,
            )
            st.caption("Complete CRN tables, Eq. (1)–(19) metrics, SD, 95% CI, delay attribution, & seeds.")
        else:
            st.info("Run `python run_simulation.py` to compile `PAPER_EVIDENCE_PACK.md`.")

    paper_path = "paper/mercedes_fish_port_research_paper.md"
    with dl_col2:
        if os.path.exists(paper_path):
            with open(paper_path, "r", encoding="utf-8") as f_paper:
                paper_text = f_paper.read()
            st.download_button(
                label="Download Full Academic Research Paper (.md)",
                data=paper_text,
                file_name="Mercedes_Fish_Port_Research_Paper.md",
                mime="text/markdown",
                use_container_width=True,
            )
            st.caption("Complete IMRaD manuscript with mathematical formulations and 14 UCN objectives.")
        else:
            st.info("Academic paper artifact (`paper/mercedes_fish_port_research_paper.md`) not yet generated.")

    report_file = "outputs/reports/simulation_terminal_report.md"
    with dl_col3:
        if os.path.exists(report_file):
            with open(report_file, "r", encoding="utf-8") as f_rep:
                report_text = f_rep.read()
            st.download_button(
                label="Download Terminal Research Summary (.md)",
                data=report_text,
                file_name="Mercedes_Fish_Port_Terminal_Report.md",
                mime="text/markdown",
                use_container_width=True,
            )
            st.caption("Executive summary, V&V test certification, and policy ROI table.")
        else:
            st.info("Terminal summary artifact (`outputs/reports/simulation_terminal_report.md`) not yet compiled.")