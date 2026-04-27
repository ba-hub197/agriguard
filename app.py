import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium
import requests
from datetime import datetime, timedelta
import random
import io
import time

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="נמו DSS",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ═══ GLOBAL ═══════════════════════════════════════════════════════════════ */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');

html, body, .stApp {
    background-color: #0f1117 !important;
    color: #e2e8f0 !important;
    font-family: 'Inter', sans-serif !important;
}

/* remove default Streamlit padding */
.block-container { padding-top: 1.5rem !important; }

/* ═══ SIDEBAR ═══════════════════════════════════════════════════════════════ */
section[data-testid="stSidebar"] {
    background-color: #0a0e17 !important;
    border-right: 1px solid rgba(0,255,136,0.12) !important;
}
section[data-testid="stSidebar"] * { color: #ffffff !important; }
section[data-testid="stSidebar"] hr { border-color: rgba(0,255,136,0.15) !important; }

/* pill-shaped radio nav */
section[data-testid="stSidebar"] [data-baseweb="radio-group"] {
    display: flex; flex-direction: column; gap: 5px;
}
section[data-testid="stSidebar"] [data-baseweb="radio"] {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(0,255,136,0.18);
    border-radius: 24px;
    padding: 8px 16px;
    transition: all 0.2s ease;
}
section[data-testid="stSidebar"] [data-baseweb="radio"]:hover {
    background: rgba(0,255,136,0.10);
    border-color: rgba(0,255,136,0.50);
}
section[data-testid="stSidebar"] [data-baseweb="radio"]:has(input:checked) {
    background: rgba(0,255,136,0.18) !important;
    border-color: #00ff88 !important;
    box-shadow: 0 0 12px rgba(0,255,136,0.20);
}
/* hide the raw radio circle */
section[data-testid="stSidebar"] [data-baseweb="radio"] [data-testid="stMarkdownContainer"] { margin-left: 0; }

/* ═══ KPI CARDS ═════════════════════════════════════════════════════════════ */
.kpi-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(0,255,136,0.30);
    border-radius: 16px;
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    padding: 28px 24px 22px;
    text-align: center;
    box-shadow: 0 4px 24px rgba(0,255,136,0.08), inset 0 1px 0 rgba(255,255,255,0.06);
    animation: kpiGlow 4s ease-in-out infinite;
}
@keyframes kpiGlow {
    0%,100% { box-shadow: 0 4px 24px rgba(0,255,136,0.08), inset 0 1px 0 rgba(255,255,255,0.06); }
    50%      { box-shadow: 0 6px 36px rgba(0,255,136,0.22), inset 0 1px 0 rgba(255,255,255,0.06); }
}
.kpi-value {
    font-size: 2.8rem; font-weight: 800; color: #ffffff;
    letter-spacing: -1px; line-height: 1.1;
}
.kpi-label {
    font-size: 0.82rem; font-weight: 500; color: rgba(255,255,255,0.55);
    text-transform: uppercase; letter-spacing: 1.5px; margin-top: 6px;
}
.kpi-change-up   { font-size: 0.85rem; color: #00ff88; font-weight: 600; margin-top: 10px; }
.kpi-change-down { font-size: 0.85rem; color: #ff6b6b; font-weight: 600; margin-top: 10px; }

/* ═══ SECTION HEADERS ════════════════════════════════════════════════════════ */
.section-header {
    font-size: 1.05rem; font-weight: 700; color: #ffffff;
    border-left: 3px solid #00ff88;
    padding-left: 12px; margin-bottom: 16px;
    letter-spacing: 0.3px;
}

/* ═══ ALERT CARDS ════════════════════════════════════════════════════════════ */
.alert-card {
    background: rgba(255,255,255,0.03);
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 9px;
    border-left: 4px solid;
    backdrop-filter: blur(6px);
}
.alert-critical { border-color: #ff6b6b; background: rgba(255,107,107,0.08); }
.alert-high     { border-color: #ff9f43; background: rgba(255,159,67,0.08);  }
.alert-medium   { border-color: #ffd93d; background: rgba(255,217,61,0.07);  }
.alert-low      { border-color: #00ff88; background: rgba(0,255,136,0.06);   }

/* ═══ GLASS PANEL ════════════════════════════════════════════════════════════ */
.glass-panel {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(0,255,136,0.20);
    border-radius: 16px;
    padding: 22px 24px;
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
}

/* ═══ MAP GLOW WRAPPER ═══════════════════════════════════════════════════════ */
.map-glow-wrapper {
    border: 1px solid rgba(0,255,136,0.35);
    border-radius: 16px;
    padding: 6px;
    box-shadow: 0 0 30px rgba(0,255,136,0.12), inset 0 0 20px rgba(0,255,136,0.04);
    overflow: hidden;
}
.map-glow-wrapper iframe {
    border-radius: 12px !important;
}

/* ═══ WEATHER CARDS ══════════════════════════════════════════════════════════ */
.weather-card {
    border-radius: 14px;
    padding: 16px 12px;
    text-align: center;
    border: 1px solid rgba(255,255,255,0.08);
    backdrop-filter: blur(8px);
    transition: transform 0.2s;
}
.weather-card:hover { transform: translateY(-2px); }
.weather-icon   { font-size: 1.8rem; }
.weather-city   { font-size: 0.82rem; font-weight: 600; color: rgba(255,255,255,0.7); margin-top: 4px; }
.weather-temp   { font-size: 1.9rem; font-weight: 800; color: #ffffff; margin: 6px 0 2px; }
.weather-meta   { font-size: 0.74rem; color: rgba(255,255,255,0.5); line-height: 1.6; }
.risk-pill {
    display: inline-block; border-radius: 20px;
    padding: 3px 10px; font-size: 0.72rem; font-weight: 600;
    margin-top: 8px;
}

/* ═══ LIVE STATUS ════════════════════════════════════════════════════════════ */
.status-live {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(0,255,136,0.10);
    border: 1px solid rgba(0,255,136,0.35);
    border-radius: 20px;
    padding: 5px 14px; font-size: 0.78rem; color: #00ff88 !important;
    font-weight: 600; letter-spacing: 0.5px;
}
.dot-red {
    width: 8px; height: 8px; background: #ff6b6b; border-radius: 50%;
    animation: blinkRed 0.85s ease-in-out infinite;
    flex-shrink: 0;
}
@keyframes blinkRed { 0%,100%{opacity:1; transform:scale(1)} 50%{opacity:0.1; transform:scale(1.5)} }

/* ═══ COUNTDOWN ══════════════════════════════════════════════════════════════ */
.countdown-badge {
    display: inline-block;
    background: rgba(0,255,136,0.06);
    border: 1px solid rgba(0,255,136,0.25);
    border-radius: 8px;
    padding: 3px 10px; font-size: 0.75rem; color: #00ff88 !important;
}

/* ═══ FARMER FORM CARD ═══════════════════════════════════════════════════════ */
.farmer-card {
    background: rgba(0,255,136,0.03);
    border: 1px solid rgba(0,255,136,0.22);
    border-radius: 16px;
    padding: 20px 22px;
    backdrop-filter: blur(10px);
}

/* ═══ MAIN TITLE ═════════════════════════════════════════════════════════════ */
.main-title {
    font-size: 2.6rem; font-weight: 800; color: #ffffff;
    letter-spacing: -1px; margin-bottom: 2px;
}
.main-title span { color: #00ff88; }
.main-subtitle {
    font-size: 0.82rem; color: rgba(255,255,255,0.4);
    letter-spacing: 2px; text-transform: uppercase;
    margin-bottom: 22px;
}

/* ═══ STREAMLIT OVERRIDES ════════════════════════════════════════════════════ */
.stDataFrame { border-radius: 12px; overflow: hidden; }
.stDownloadButton button {
    background: rgba(0,255,136,0.10) !important;
    border: 1px solid rgba(0,255,136,0.35) !important;
    color: #00ff88 !important;
    border-radius: 10px !important;
}
.stDownloadButton button:hover {
    background: rgba(0,255,136,0.20) !important;
}
div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(0,255,136,0.18);
    border-radius: 12px;
    padding: 12px 16px;
}
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────────────────
RNG = np.random.default_rng(42)
random.seed(42)

REGIONS  = ["גליל", "עמקים", "שרון", "שפלה", "חוף כרמל", "נגב צפוני", "נגב דרומי", "בקעת הירדן"]
PESTS    = ["Whitefly", "Thrips", "Botrytis", "Powdery Mildew", "Aphids", "Rust", "Fusarium",
            "עש הקמה", "מיני זבוב לבן"]
CROPS    = ["עגבנייה", "פלפל", "מלפפון", "חיטה", "כותנה", "הדרים", "ענבים"]
SOURCES  = ["חקלאי", "מפקח", "מעבדה", "בית אריזה", "קבוצת מומחים"]
STATUSES = ["חדש", "בבדיקה", "מאושר", "נסגר"]

SOURCE_CONFIDENCE = {
    "חקלאי": 0.75, "מפקח": 0.95, "מעבדה": 0.98,
    "בית אריזה": 0.85, "קבוצת מומחים": 0.92,
}

REGION_COORDS = {
    "גליל":       (32.90, 35.50),
    "עמקים":      (32.65, 35.30),
    "שרון":       (32.30, 34.90),
    "שפלה":       (31.85, 34.90),
    "חוף כרמל":   (32.75, 34.97),
    "נגב צפוני":  (31.40, 34.75),
    "נגב דרומי":  (30.60, 34.80),
    "בקעת הירדן": (32.00, 35.50),
}

WEATHER_CITIES = {
    "תל אביב": (32.08, 34.78, "🏖️"),
    "חיפה":    (32.79, 34.99, "⛵"),
    "באר שבע": (31.25, 34.79, "🌵"),
    "ירושלים": (31.78, 35.22, "🕌"),
    "אילת":    (29.56, 34.95, "🏝️"),
}

# Vibrant chart palette
CHART_COLORS = ["#00ff88", "#ff6b6b", "#ffd93d", "#6bcbff", "#ff9f43", "#c56bff", "#ff6bb5"]

PLOTLY_THEME = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#e2e8f0",
    colorway=CHART_COLORS,
)

GRID_STYLE = dict(
    xaxis=dict(gridcolor="rgba(255,255,255,0.07)", showgrid=True,
               zeroline=False, linecolor="rgba(255,255,255,0.1)"),
    yaxis=dict(gridcolor="rgba(255,255,255,0.07)", showgrid=True,
               zeroline=False, linecolor="rgba(255,255,255,0.1)"),
)

# ── Session state ─────────────────────────────────────────────────────────────
if "reports"            not in st.session_state: st.session_state.reports = []
if "refresh_tick"       not in st.session_state: st.session_state.refresh_tick = 0
if "last_refresh_time"  not in st.session_state: st.session_state.last_refresh_time = time.time()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding:16px 0 24px 0;">
        <div style="font-size:2.8rem; line-height:1;">🌿</div>
        <div style="font-size:2.2rem; font-weight:800; color:#ffffff;
                    letter-spacing:3px; margin-top:6px;">נמו</div>
        <div style="font-size:0.75rem; font-weight:700; color:#00ff88;
                    letter-spacing:6px; text-transform:uppercase; margin-top:2px;">DSS</div>
        <div style="font-size:0.68rem; color:rgba(255,255,255,0.4);
                    margin-top:6px;">מערכת ניטור לאומית – חקלאות</div>
        <div style="margin-top:14px;">
            <div class="status-live">
                <span class="dot-red"></span> System Status: Live
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "nav",
        options=["📊 לוח בקרה חי", "📝 דיווח חקלאי", "🚨 זרימת התראות", "📈 ניתוח מגמות"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown(
        f"<div style='font-size:0.72rem; color:rgba(255,255,255,0.35);'>"
        f"עדכון: {datetime.now().strftime('%d/%m/%Y %H:%M')}</div>",
        unsafe_allow_html=True,
    )
    countdown_slot = st.empty()


# ═══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

@st.cache_data(ttl=600)
def fetch_weather():
    results = {}
    for city, (lat, lon, icon) in WEATHER_CITIES.items():
        try:
            url = (
                "https://api.open-meteo.com/v1/forecast"
                f"?latitude={lat}&longitude={lon}"
                "&current=temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation"
                "&timezone=Asia/Jerusalem"
            )
            r = requests.get(url, timeout=5)
            c = r.json()["current"]
            results[city] = {
                "temp":     c["temperature_2m"],
                "humidity": c["relative_humidity_2m"],
                "wind":     c["wind_speed_10m"],
                "rain":     c.get("precipitation", 0),
                "icon":     icon,
            }
        except Exception:
            results[city] = {"temp": "–", "humidity": "–", "wind": "–", "rain": "–", "icon": icon}
    return results


def weather_risk(temp, humidity):
    """Return (label, bg_color, text_color) based on agro-risk heuristic."""
    if temp == "–" or humidity == "–":
        return "⬜ אין נתון", "rgba(120,120,120,0.15)", "#aaa"
    t, h = float(temp), float(humidity)
    if t > 32 and h < 35:
        return "🔴 סיכון גבוה", "rgba(255,107,107,0.18)", "#ff6b6b"
    elif t > 28 or h > 72:
        return "🟡 סיכון בינוני", "rgba(255,217,61,0.15)", "#ffd93d"
    return "🟢 סיכון נמוך", "rgba(0,255,136,0.12)", "#00ff88"


@st.cache_data
def make_30day_reports():
    dates = pd.date_range(end=datetime.today(), periods=30, freq="D")
    base_counts = {
        "Whitefly": 14, "Thrips": 10, "Botrytis": 7,
        "Powdery Mildew": 8, "Aphids": 12, "Rust": 5, "Fusarium": 4,
    }
    rows = []
    for d in dates:
        for pest, base in base_counts.items():
            rows.append({"date": d, "pest": pest, "count": max(0, int(RNG.normal(base, 3)))})
    return pd.DataFrame(rows)


@st.cache_data
def make_alert_data(n=15):
    rng2        = np.random.default_rng(42)
    sev_list    = ["קריטי", "גבוה", "בינוני", "נמוך"]
    sev_weights = [0.15, 0.30, 0.35, 0.20]
    pest_base   = ["Whitefly", "Thrips", "Botrytis", "Powdery Mildew", "Aphids", "Rust", "Fusarium"]
    rows = []
    for _ in range(n):
        ts  = datetime.now() - timedelta(hours=int(rng2.integers(0, 72)))
        sev = rng2.choice(sev_list, p=sev_weights)
        src = rng2.choice(SOURCES)
        rows.append({
            "זמן":    ts.strftime("%d/%m %H:%M"),
            "אזור":   rng2.choice(REGIONS),
            "מזיק":   rng2.choice(pest_base),
            "חומרה":  sev,
            "מקור":   src,
            "ביטחון": round(SOURCE_CONFIDENCE[src] + rng2.uniform(-0.05, 0.05), 2),
            "סטטוס":  rng2.choice(STATUSES),
        })
    return pd.DataFrame(rows)


@st.cache_data
def make_trend_data():
    months   = pd.date_range("2025-01-01", periods=12, freq="MS")
    pest_peak = {
        "Whitefly":      [6, 7, 8, 9],
        "Thrips":        [5, 6, 7, 8],
        "Botrytis":      [11, 12, 1, 2],
        "Powdery Mildew":[3, 4, 10, 11],
        "Aphids":        [3, 4, 5, 9, 10],
    }
    rows = []
    for month in months:
        for region in REGIONS[:5]:
            for pest, peaks in pest_peak.items():
                base = 20 if month.month in peaks else 6
                rows.append({"month": month, "region": region, "pest": pest,
                              "reports": max(0, int(RNG.normal(base, 4)))})
    return pd.DataFrame(rows)


def confidence_badge(score):
    if score >= 0.90: return "🟢 גבוה"
    if score >= 0.75: return "🟡 בינוני"
    return "🔴 נמוך"


def severity_css(sev):
    return {"קריטי": "alert-critical", "גבוה": "alert-high",
            "בינוני": "alert-medium",  "נמוך": "alert-low"}.get(sev, "alert-low")


def render_kpi(col, val, label, change_str, is_up):
    arrow        = "↑" if is_up else "↓"
    change_class = "kpi-change-up" if is_up else "kpi-change-down"
    col.markdown(
        f'<div class="kpi-card">'
        f'<div class="kpi-value">{val}</div>'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="{change_class}">{arrow} {change_str} vs אתמול</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


# ── Auto-refresh ──────────────────────────────────────────────────────────────
REFRESH_INTERVAL = 30

def run_auto_refresh():
    st.session_state.refresh_tick += 1
    remaining = max(0, REFRESH_INTERVAL - (st.session_state.refresh_tick % REFRESH_INTERVAL))
    countdown_slot.markdown(
        f'<div class="countdown-badge">🔄 רענון בעוד {remaining}s</div>',
        unsafe_allow_html=True,
    )
    if remaining == 0:
        st.session_state.last_refresh_time = time.time()
    time.sleep(1)
    st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 1 – Live Dashboard
# ═══════════════════════════════════════════════════════════════════════════════
if page == "📊 לוח בקרה חי":

    # ── Title ──
    st.markdown(
        '<div class="main-title">נמו <span>DSS</span></div>'
        f'<div class="main-subtitle">'
        f'מערכת ניטור לאומית &nbsp;·&nbsp; {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}'
        f'</div>',
        unsafe_allow_html=True,
    )

    # ── 3 KPI cards ──
    df30        = make_30day_reports()
    today_total = int(df30[df30["date"] == df30["date"].max()]["count"].sum())
    kpi_data    = [
        (today_total, "דיווחים היום",   "+12%", True),
        (9,           "התראות פעילות", "-5%",  False),
        (6,           "אזורים מושפעים", "+2%",  True),
    ]
    c1, c2, c3 = st.columns(3, gap="medium")
    for col, (val, label, chg, up) in zip([c1, c2, c3], kpi_data):
        render_kpi(col, val, label, chg, up)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Map + Line chart ──
    col_map, col_line = st.columns([1.1, 1], gap="medium")

    with col_map:
        st.markdown("<div class='section-header'>🗺️ מפת התפרצויות – ישראל</div>",
                    unsafe_allow_html=True)
        rng_map = np.random.default_rng(42)
        m = folium.Map(location=[31.5, 35.0], zoom_start=7, tiles="CartoDB dark_matter")
        for region, (lat, lon) in REGION_COORDS.items():
            n_rep  = int(rng_map.integers(3, 25))
            radius = 8 + n_rep * 0.8
            color  = "#ff6b6b" if n_rep > 18 else "#ff9f43" if n_rep > 12 else "#ffd93d"
            folium.CircleMarker(
                location=[lat + rng_map.uniform(-0.05, 0.05),
                           lon + rng_map.uniform(-0.05, 0.05)],
                radius=radius, color=color, fill=True,
                fill_color=color, fill_opacity=0.70,
                popup=folium.Popup(f"<b>{region}</b><br>דיווחים: {n_rep}", max_width=150),
                tooltip=f"{region}: {n_rep} דיווחים",
            ).add_to(m)
        st.markdown('<div class="map-glow-wrapper">', unsafe_allow_html=True)
        st_folium(m, width=None, height=450)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_line:
        st.markdown("<div class='section-header'>📅 דיווחים – 30 יום אחרונים</div>",
                    unsafe_allow_html=True)
        fig_line = px.line(
            df30, x="date", y="count", color="pest",
            labels={"date": "תאריך", "count": "דיווחים", "pest": "מזיק"},
            line_shape="spline",
        )
        fig_line.update_layout(
            **PLOTLY_THEME, **GRID_STYLE,
            height=440, legend_title_text="מזיק",
            margin=dict(t=10, b=30, l=30, r=10),
            legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(255,255,255,0.1)", borderwidth=1),
        )
        fig_line.update_traces(line_width=2.2)
        st.plotly_chart(fig_line, use_container_width=True)

    # ── Bar + Confidence ──
    col_bar, col_conf = st.columns(2, gap="medium")

    with col_bar:
        st.markdown("<div class='section-header'>📦 דיווחים לפי מקור</div>",
                    unsafe_allow_html=True)
        df_src = pd.DataFrame({
            "מקור": ["חקלאי", "מפקח", "מעבדה", "בית אריזה", "קבוצת מומחים"],
            "כמות": [134, 87, 42, 61, 28],
        })
        fig_bar = px.bar(df_src, x="מקור", y="כמות",
                         color="כמות", color_continuous_scale=["#0d3d2a", "#00ff88"])
        fig_bar.update_layout(
            **PLOTLY_THEME, **GRID_STYLE,
            height=300, coloraxis_showscale=False,
            margin=dict(t=10, b=30, l=30, r=10),
        )
        fig_bar.update_traces(marker_line_width=0)
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_conf:
        st.markdown("<div class='section-header'>🎯 רמת ביטחון לפי מקור</div>",
                    unsafe_allow_html=True)
        df_conf = pd.DataFrame([
            {"מקור": src, "ביטחון": round(val + RNG.uniform(-0.02, 0.02), 2)}
            for src, val in SOURCE_CONFIDENCE.items()
        ])
        df_conf["רמה"] = df_conf["ביטחון"].apply(
            lambda x: "גבוה" if x >= 0.90 else ("בינוני" if x >= 0.75 else "נמוך")
        )
        fig_conf = px.bar(df_conf, x="מקור", y="ביטחון", color="רמה",
                          color_discrete_map={"גבוה": "#00ff88", "בינוני": "#ffd93d", "נמוך": "#ff6b6b"},
                          range_y=[0, 1])
        fig_conf.update_layout(
            **PLOTLY_THEME, **GRID_STYLE,
            height=300, margin=dict(t=10, b=30, l=30, r=10),
        )
        fig_conf.add_hline(y=0.90, line_dash="dash", line_color="#00ff88",
                           annotation_text="סף גבוה", annotation_position="top right",
                           annotation_font_color="#00ff88")
        fig_conf.add_hline(y=0.75, line_dash="dash", line_color="#ffd93d",
                           annotation_text="סף בינוני", annotation_position="top right",
                           annotation_font_color="#ffd93d")
        fig_conf.update_traces(marker_line_width=0)
        st.plotly_chart(fig_conf, use_container_width=True)

    # ══════════════════════════════════════════════════
    # FARMER FIELD REPORT SECTION
    # ══════════════════════════════════════════════════
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div class='section-header'>🚜 דיווח מהשטח – חקלאי</div>", unsafe_allow_html=True)

    st.markdown('<div class="farmer-card">', unsafe_allow_html=True)
    with st.form("dashboard_farmer_form", clear_on_submit=True):
        fa1, fa2, fa3 = st.columns(3, gap="medium")
        with fa1:
            farmer_name     = st.text_input("👤 שם החקלאי", placeholder="ישראל ישראלי")
            farmer_region   = st.selectbox("📍 אזור", REGIONS, key="fa_region")
            farmer_crop     = st.selectbox("🌱 סוג גידול", CROPS, key="fa_crop")
        with fa2:
            farmer_pest     = st.selectbox("🦟 מחלה / מזיק", PESTS, key="fa_pest")
            farmer_severity = st.slider("⚠️ חומרה", 1, 5, 2, key="fa_sev")
            farmer_location = st.text_input("📌 מיקום מדויק", placeholder="שם שדה / מספר חלקה")
        with fa3:
            farmer_notes = st.text_area(
                "📝 הערות נוספות",
                placeholder="תאר סימפטומים, אזור נגוע, שיעור נגיעות משוער...",
                height=152,
            )
        submitted_field = st.form_submit_button("📤 שלח דיווח", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    if submitted_field:
        conf         = round(SOURCE_CONFIDENCE["חקלאי"] + random.uniform(-0.04, 0.04), 2)
        sev_label    = {1:"נמוך", 2:"נמוך-בינוני", 3:"בינוני", 4:"גבוה", 5:"קריטי"}[farmer_severity]
        display_name = farmer_name.strip() or "חקלאי אנונימי"
        st.session_state.reports.append({
            "זמן":    datetime.now().strftime("%d/%m %H:%M"),
            "שם":     display_name,
            "מזיק":   farmer_pest,
            "אזור":   farmer_region,
            "חומרה":  f"{farmer_severity} – {sev_label}",
            "גידול":  farmer_crop,
            "מיקום":  farmer_location or "–",
            "מקור":   "חקלאי",
            "ביטחון": conf,
            "הערות":  farmer_notes or "–",
        })
        st.toast(
            f"✅ תודה {display_name}! הדיווח נקלט – ביטחון: {confidence_badge(conf)} ({conf:.0%})",
            icon="🌿",
        )

    if st.session_state.reports:
        st.markdown(
            f"<div style='font-size:0.85rem; color:#00ff88; margin-top:14px; font-weight:600;'>"
            f"📋 {len(st.session_state.reports)} דיווחים בסשן זה</div>",
            unsafe_allow_html=True,
        )
        df_rep = pd.DataFrame(st.session_state.reports)
        st.dataframe(
            df_rep, use_container_width=True, hide_index=True,
            column_config={
                "ביטחון": st.column_config.ProgressColumn(
                    "ביטחון", min_value=0, max_value=1, format="%.2f"
                )
            },
        )

    # ── Weather strip (5 cities with risk) ──
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div class='section-header'>🌤️ מזג אוויר ורמת סיכון – 5 ערים</div>",
                unsafe_allow_html=True)
    weather = fetch_weather()
    wcols   = st.columns(5, gap="small")
    for (city, data), wcol in zip(weather.items(), wcols):
        temp       = f"{data['temp']}°C"  if data["temp"]  != "–" else "–"
        rain       = f"{data['rain']} mm" if data["rain"]  != "–" else "–"
        risk_label, risk_bg, risk_color = weather_risk(data["temp"], data["humidity"])
        with wcol:
            st.markdown(
                f'<div class="weather-card" style="background:{risk_bg};">'
                f'<div class="weather-icon">{data["icon"]}</div>'
                f'<div class="weather-city">{city}</div>'
                f'<div class="weather-temp">{temp}</div>'
                f'<div class="weather-meta">'
                f'💧 {data["humidity"]}%<br>💨 {data["wind"]} km/h<br>🌧️ {rain}'
                f'</div>'
                f'<div class="risk-pill" style="background:rgba(0,0,0,0.25); color:{risk_color};'
                f' border:1px solid {risk_color}33;">{risk_label}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    # Auto-refresh — must be last
    run_auto_refresh()


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 2 – Farmer Report (dedicated page)
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📝 דיווח חקלאי":
    st.markdown(
        '<div class="main-title">📝 <span>דיווח חקלאי</span></div>'
        '<div class="main-subtitle">נמו DSS &nbsp;·&nbsp; שלח דיווח מפורט על מזיק או מחלה</div>',
        unsafe_allow_html=True,
    )

    col_form, col_table = st.columns([1, 1.4], gap="large")

    with col_form:
        st.markdown("<div class='section-header'>📋 טופס דיווח מלא</div>", unsafe_allow_html=True)
        with st.form("full_report_form", clear_on_submit=True):
            farmer_name2    = st.text_input("👤 שם החקלאי", placeholder="ישראל ישראלי")
            pest2           = st.selectbox("🦟 סוג מזיק / מחלה", PESTS)
            region2         = st.selectbox("📍 אזור", REGIONS)
            severity2       = st.slider("⚠️ חומרה (1 = קל, 5 = קריטי)", 1, 5, 3)
            crop2           = st.selectbox("🌱 סוג גידול", CROPS)
            location2       = st.text_input("📌 מיקום מדויק", placeholder="שם שדה / מספר חלקה")
            source2         = st.selectbox("👤 מקור הדיווח", SOURCES)
            notes2          = st.text_area("📝 הערות נוספות", placeholder="תאר את הסימפטומים שנצפו...")
            submitted2      = st.form_submit_button("📤 שלח דיווח", use_container_width=True)

        if submitted2:
            conf2        = round(SOURCE_CONFIDENCE[source2] + random.uniform(-0.04, 0.04), 2)
            sev_label2   = {1:"נמוך", 2:"נמוך-בינוני", 3:"בינוני", 4:"גבוה", 5:"קריטי"}[severity2]
            display_name2 = farmer_name2.strip() or "חקלאי אנונימי"
            st.session_state.reports.append({
                "זמן":    datetime.now().strftime("%d/%m %H:%M"),
                "שם":     display_name2,
                "מזיק":   pest2,
                "אזור":   region2,
                "חומרה":  f"{severity2} – {sev_label2}",
                "גידול":  crop2,
                "מיקום":  location2 or "–",
                "מקור":   source2,
                "ביטחון": conf2,
                "הערות":  notes2 or "–",
            })
            st.success("✅ הדיווח נקלט בהצלחה!")
            st.info(f"רמת ביטחון מחושבת: **{confidence_badge(conf2)}** ({conf2:.0%})")

    with col_table:
        st.markdown("<div class='section-header'>📊 דיווחים שהוגשו בסשן זה</div>",
                    unsafe_allow_html=True)
        if st.session_state.reports:
            df_rep2 = pd.DataFrame(st.session_state.reports)
            st.dataframe(
                df_rep2, use_container_width=True, hide_index=True,
                column_config={
                    "ביטחון": st.column_config.ProgressColumn(
                        "ביטחון", min_value=0, max_value=1, format="%.2f"
                    )
                },
            )
            st.caption(f'סה"כ {len(st.session_state.reports)} דיווחים בסשן זה')
        else:
            st.markdown("""
            <div class="glass-panel" style="text-align:center; padding:60px 20px;">
                <div style="font-size:2.5rem;">📭</div>
                <div style="color:rgba(255,255,255,0.6); margin-top:8px;">אין דיווחים עדיין</div>
                <div style="font-size:0.8rem; color:rgba(255,255,255,0.3); margin-top:6px;">
                    מלא את הטופס ולחץ "שלח דיווח"
                </div>
            </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 3 – Alert Feed
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🚨 זרימת התראות":
    st.markdown(
        '<div class="main-title">🚨 <span>זרימת התראות</span></div>'
        '<div class="main-subtitle">נמו DSS &nbsp;·&nbsp; Real-time alert monitoring</div>',
        unsafe_allow_html=True,
    )

    df_alerts = make_alert_data(15)

    with st.sidebar:
        st.markdown("---")
        st.markdown("**🔍 סינון התראות**")
        f_region = st.multiselect("אזור",   REGIONS,  default=REGIONS)
        f_pest   = st.multiselect("מזיק",
                                  ["Whitefly","Thrips","Botrytis","Powdery Mildew",
                                   "Aphids","Rust","Fusarium"],
                                  default=["Whitefly","Thrips","Botrytis","Powdery Mildew",
                                           "Aphids","Rust","Fusarium"])
        f_sev    = st.multiselect("חומרה",  ["קריטי","גבוה","בינוני","נמוך"],
                                  default=["קריטי","גבוה","בינוני","נמוך"])
        f_status = st.multiselect("סטטוס",  STATUSES, default=STATUSES)

    mask = (
        df_alerts["אזור"].isin(f_region)  &
        df_alerts["מזיק"].isin(f_pest)    &
        df_alerts["חומרה"].isin(f_sev)    &
        df_alerts["סטטוס"].isin(f_status)
    )
    df_filtered = df_alerts[mask].reset_index(drop=True)

    col_feed, col_stats = st.columns([1.4, 1], gap="large")

    with col_feed:
        st.markdown(
            f"<div class='section-header'>📡 התראות ({len(df_filtered)} מוצגות)</div>",
            unsafe_allow_html=True,
        )
        status_icon = {"חדש":"🆕","בבדיקה":"🔍","מאושר":"✅","נסגר":"🔒"}
        for _, row in df_filtered.iterrows():
            css = severity_css(row["חומרה"])
            st.markdown(
                f'<div class="alert-card {css}">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;">'
                f'<span style="font-weight:700;font-size:1rem;">🦟 {row["מזיק"]} – {row["אזור"]}</span>'
                f'<span style="font-size:0.78rem;color:rgba(255,255,255,0.4);">{row["זמן"]}</span>'
                f'</div>'
                f'<div style="margin-top:6px;font-size:0.85rem;color:rgba(255,255,255,0.65);">'
                f'⚠️ <b>{row["חומרה"]}</b> &nbsp;|&nbsp; '
                f'👤 <b>{row["מקור"]}</b> &nbsp;|&nbsp; '
                f'🎯 <b>{row["ביטחון"]:.0%}</b> &nbsp;|&nbsp; '
                f'{status_icon.get(row["סטטוס"],"")} <b>{row["סטטוס"]}</b>'
                f'</div></div>',
                unsafe_allow_html=True,
            )

        csv_buf = io.StringIO()
        df_filtered.to_csv(csv_buf, index=False, encoding="utf-8-sig")
        st.download_button(
            label='📥 ייצא ל-CSV (דו"ח רגולטורי)',
            data=csv_buf.getvalue().encode("utf-8-sig"),
            file_name=f"nemo_alerts_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv",
        )

    with col_stats:
        st.markdown("<div class='section-header'>📊 סטטיסטיקות</div>", unsafe_allow_html=True)

        sev_counts         = df_filtered["חומרה"].value_counts().reset_index()
        sev_counts.columns = ["חומרה", "כמות"]
        color_map          = {"קריטי":"#ff6b6b","גבוה":"#ff9f43","בינוני":"#ffd93d","נמוך":"#00ff88"}
        fig_pie = px.pie(sev_counts, names="חומרה", values="כמות",
                         color="חומרה", color_discrete_map=color_map, title="התפלגות חומרה",
                         hole=0.4)
        fig_pie.update_layout(**PLOTLY_THEME, height=280, margin=dict(t=40,b=0,l=0,r=0),
                              title_font_color="#ffffff")
        fig_pie.update_traces(textfont_size=12)
        st.plotly_chart(fig_pie, use_container_width=True)

        status_counts         = df_filtered["סטטוס"].value_counts().reset_index()
        status_counts.columns = ["סטטוס", "כמות"]
        fig_status = px.bar(status_counts, x="סטטוס", y="כמות", title="סטטוס התראות",
                            color="כמות", color_continuous_scale=["#0d3d2a","#00ff88"])
        fig_status.update_layout(**PLOTLY_THEME, **GRID_STYLE, height=250,
                                 coloraxis_showscale=False, margin=dict(t=40,b=30,l=30,r=10),
                                 title_font_color="#ffffff")
        fig_status.update_traces(marker_line_width=0)
        st.plotly_chart(fig_status, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 4 – Trend Analysis
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📈 ניתוח מגמות":
    st.markdown(
        '<div class="main-title">📈 <span>ניתוח מגמות</span></div>'
        '<div class="main-subtitle">נמו DSS &nbsp;·&nbsp; 12 חודשי נתוני מזיקים</div>',
        unsafe_allow_html=True,
    )

    df_trend  = make_trend_data()
    all_pests = df_trend["pest"].unique().tolist()

    st.markdown("<div class='section-header'>📅 מגמת מזיקים לאורך 12 חודשים</div>",
                unsafe_allow_html=True)
    pest_filter = st.multiselect("בחר מזיקים להצגה", all_pests, default=all_pests, key="trend_pest")

    df_agg = (
        df_trend[df_trend["pest"].isin(pest_filter)]
        .groupby(["month","pest"])["reports"].sum().reset_index()
    )

    fig_trend = px.line(
        df_agg, x="month", y="reports", color="pest", markers=True,
        labels={"month":"חודש","reports":"דיווחים","pest":"מזיק"},
        line_shape="spline",
        color_discrete_sequence=CHART_COLORS,
    )
    fig_trend.update_layout(
        **PLOTLY_THEME, **GRID_STYLE,
        height=420, margin=dict(t=20,b=30,l=40,r=20),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(255,255,255,0.08)", borderwidth=1),
    )
    fig_trend.update_traces(line_width=2.5)

    total_anomalies = 0
    for pest in pest_filter:
        sub    = df_agg[df_agg["pest"] == pest]
        mean_v, std_v = sub["reports"].mean(), sub["reports"].std()
        anom   = sub[sub["reports"] > mean_v + 2 * std_v]
        total_anomalies += len(anom)
        if not anom.empty:
            fig_trend.add_scatter(
                x=anom["month"], y=anom["reports"], mode="markers",
                marker=dict(color="#ff6b6b", size=13, symbol="circle-open", line_width=3),
                name=f"חריגה – {pest}", showlegend=True,
            )

    st.plotly_chart(fig_trend, use_container_width=True)
    st.markdown("<br>", unsafe_allow_html=True)

    col_heat, col_info = st.columns([1.4, 1], gap="large")

    with col_heat:
        st.markdown("<div class='section-header'>🟥 מטריצת עצמה: מזיק × אזור</div>",
                    unsafe_allow_html=True)
        df_matrix = df_trend.groupby(["pest","region"])["reports"].sum().reset_index()
        df_pivot  = df_matrix.pivot(index="pest", columns="region", values="reports").fillna(0)
        fig_heat  = px.imshow(
            df_pivot,
            color_continuous_scale=["#0a0e17","#0d3d2a","#00cc6a","#00ff88","#80ffc4"],
            labels={"x":"אזור","y":"מזיק","color":"דיווחים"},
            text_auto=True,
        )
        fig_heat.update_layout(**PLOTLY_THEME, height=380,
                               margin=dict(t=20,b=40,l=110,r=20))
        st.plotly_chart(fig_heat, use_container_width=True)

    with col_info:
        st.markdown("<div class='section-header'>📌 עונתיות מזיקים</div>", unsafe_allow_html=True)
        season_info = {
            "Whitefly":      ("קיץ",        "יוני – ספטמבר",              "#ff9f43"),
            "Thrips":        ("אביב-קיץ",   "מאי – אוגוסט",               "#ffd93d"),
            "Botrytis":      ("חורף",       "נובמבר – פברואר",             "#6bcbff"),
            "Powdery Mildew":("מעבר עונות", "מרץ–אפריל, אוקטובר–נובמבר", "#c56bff"),
            "Aphids":        ("אביב וסתיו", "מרץ–מאי, ספטמבר–אוקטובר",  "#00ff88"),
        }
        for pest, (season, months_str, color) in season_info.items():
            st.markdown(
                f'<div style="border-left:3px solid {color}; padding:10px 14px; '
                f'background:rgba(255,255,255,0.03); border-radius:0 10px 10px 0; '
                f'margin-bottom:9px; backdrop-filter:blur(4px);">'
                f'<div style="font-weight:700; color:{color}; font-size:0.9rem;">{pest}</div>'
                f'<div style="font-size:0.79rem; color:rgba(255,255,255,0.5); margin-top:2px;">'
                f'⏱ {season} &nbsp;·&nbsp; 📅 {months_str}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.metric(
            "🔴 חריגות שאותרו (>2σ)", total_anomalies,
            help="מספר נקודות זמן שבהן הדיווחים חרגו ב-2 סטיות תקן מעל הממוצע",
        )
