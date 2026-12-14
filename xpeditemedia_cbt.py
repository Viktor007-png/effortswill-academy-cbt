from __future__ import annotations

import base64
import hashlib
import json
import random
import re
import string
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# ---------------------------------------------------------------------------
# Page & branding configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="xpediteMedia CBT · IT Solutions",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Asset Discovery & Built-in xpediteMedia Studio Background
# ---------------------------------------------------------------------------
_APP_DIR = Path(__file__).parent
_ASSETS = _APP_DIR / "assets"
_DATA_DIR = _APP_DIR / "data"


def _find_image_file(names: list[str], fallback_keyword: str | None = None) -> Path | None:
    """Find an image file across assets, root, and data folders."""
    search_dirs = [_ASSETS, _APP_DIR, _DATA_DIR / "images"]
    for d in search_dirs:
        if not d.is_dir():
            continue
        for name in names:
            p = d / name
            if p.is_file() and p.stat().st_size > 0:
                return p
        if fallback_keyword:
            try:
                for p in d.iterdir():
                    if p.is_file() and p.suffix.lower() in {".jpeg", ".jpg", ".png", ".webp"}:
                        if fallback_keyword in p.stem.lower():
                            return p
            except OSError:
                pass
    return None


def _img_to_data_uri(path: Path | None) -> str:
    """Convert an image file to a base64 data URI."""
    if not path or not path.exists():
        return ""
    suffix = path.suffix.lower()
    if suffix in {".jpg", ".jpeg"}:
        mime = "image/jpeg"
    elif suffix == ".png":
        mime = "image/png"
    elif suffix == ".webp":
        mime = "image/webp"
    else:
        mime = "image/jpeg"
    try:
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{data}"
    except OSError:
        return ""


def _build_xpedite_logo_uri() -> str:
    """Distinctive SVG logo for xpediteMedia IT Solutions."""
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="120" height="120">
  <defs>
    <linearGradient id="lg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#6366f1"/>
      <stop offset="55%" stop-color="#4f46e5"/>
      <stop offset="100%" stop-color="#0d9488"/>
    </linearGradient>
    <linearGradient id="lg2" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#22d3ee"/>
      <stop offset="100%" stop-color="#a78bfa"/>
    </linearGradient>
  </defs>
  <rect width="120" height="120" rx="28" fill="#0b1120"/>
  <rect x="4" y="4" width="112" height="112" rx="24" fill="none" stroke="url(#lg)" stroke-width="2.5" opacity="0.9"/>
  <!-- Abstract speed / media arcs -->
  <path d="M28 78 Q48 38 72 52 Q90 62 96 42" fill="none" stroke="url(#lg2)" stroke-width="5" stroke-linecap="round"/>
  <path d="M24 88 Q50 48 78 62 Q94 70 100 52" fill="none" stroke="#6366f1" stroke-width="2.5" stroke-linecap="round" opacity="0.55"/>
  <!-- Central monogram node -->
  <circle cx="60" cy="58" r="11" fill="url(#lg)"/>
  <circle cx="60" cy="58" r="5.5" fill="#f8fafc"/>
  <!-- Subtle circuit dots -->
  <circle cx="34" cy="36" r="2.8" fill="#22d3ee" opacity="0.85"/>
  <circle cx="88" cy="78" r="2.8" fill="#a78bfa" opacity="0.85"/>
  <circle cx="42" cy="92" r="2" fill="#6366f1" opacity="0.6"/>
</svg>"""
    encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def _build_xpedite_bg_uri() -> str:
    """Generate a richer midnight studio background with depth and subtle educational tech feel."""
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
      <defs>
        <linearGradient id="baseGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#050814"/>
          <stop offset="40%" stop-color="#0c1222"/>
          <stop offset="100%" stop-color="#0f1c2e"/>
        </linearGradient>
        <radialGradient id="glowIndigo" cx="12%" cy="18%" r="55%">
          <stop offset="0%" stop-color="#4f46e5" stop-opacity="0.55"/>
          <stop offset="50%" stop-color="#3730a3" stop-opacity="0.18"/>
          <stop offset="100%" stop-color="#050814" stop-opacity="0"/>
        </radialGradient>
        <radialGradient id="glowTeal" cx="88%" cy="82%" r="52%">
          <stop offset="0%" stop-color="#0d9488" stop-opacity="0.48"/>
          <stop offset="45%" stop-color="#0f766e" stop-opacity="0.14"/>
          <stop offset="100%" stop-color="#050814" stop-opacity="0"/>
        </radialGradient>
        <radialGradient id="glowViolet" cx="70%" cy="12%" r="38%">
          <stop offset="0%" stop-color="#7c3aed" stop-opacity="0.28"/>
          <stop offset="100%" stop-color="#050814" stop-opacity="0"/>
        </radialGradient>
        <pattern id="techGrid" width="56" height="56" patternUnits="userSpaceOnUse">
          <path d="M 56 0 L 0 0 0 56" fill="none" stroke="#94a3b8" stroke-opacity="0.07" stroke-width="1"/>
          <circle cx="0" cy="0" r="1.4" fill="#38bdf8" fill-opacity="0.18"/>
        </pattern>
        <linearGradient id="waveLine1" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#6366f1" stop-opacity="0.04"/>
          <stop offset="45%" stop-color="#38bdf8" stop-opacity="0.38"/>
          <stop offset="100%" stop-color="#14b8a6" stop-opacity="0.06"/>
        </linearGradient>
      </defs>
      <rect width="1600" height="900" fill="url(#baseGrad)"/>
      <rect width="1600" height="900" fill="url(#techGrid)"/>
      <rect width="1600" height="900" fill="url(#glowIndigo)"/>
      <rect width="1600" height="900" fill="url(#glowTeal)"/>
      <rect width="1600" height="900" fill="url(#glowViolet)"/>
      <!-- Soft horizon waves -->
      <path d="M-80,640 C280,490 540,780 900,600 C1200,450 1420,610 1740,440 L1740,960 L-80,960 Z"
            fill="#0a1220" fill-opacity="0.62"/>
      <path d="M-80,700 C320,550 600,820 960,650 C1260,510 1460,670 1740,530"
            fill="none" stroke="url(#waveLine1)" stroke-width="2.8"/>
      <path d="M-80,750 C340,610 630,855 1000,690 C1300,560 1500,715 1740,595"
            fill="none" stroke="url(#waveLine1)" stroke-width="1.6" stroke-opacity="0.65"/>
      <path d="M-40,210 C300,100 640,300 1000,170 C1280,70 1510,200 1720,120"
            fill="none" stroke="#818cf8" stroke-opacity="0.16" stroke-width="1.7"/>
      <!-- Orbital rings suggesting knowledge / digital orbit -->
      <circle cx="1340" cy="190" r="130" fill="none" stroke="#38bdf8" stroke-opacity="0.11" stroke-width="1.4"/>
      <circle cx="1340" cy="190" r="195" fill="none" stroke="#6366f1" stroke-opacity="0.07" stroke-width="1"/>
      <circle cx="220" cy="720" r="165" fill="none" stroke="#14b8a6" stroke-opacity="0.11" stroke-width="1.4"/>
      <!-- Subtle floating nodes -->
      <circle cx="1180" cy="320" r="3" fill="#22d3ee" fill-opacity="0.35"/>
      <circle cx="420" cy="180" r="2.5" fill="#a78bfa" fill-opacity="0.4"/>
      <circle cx="980" cy="780" r="2.2" fill="#38bdf8" fill-opacity="0.3"/>
    </svg>"""
    encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


_LOGO_PATH = _find_image_file(
    ["xpeditemedia_logo.png", "xpeditemedia_logo.jpeg", "xpedite_logo.png", "logo.jpeg", "logo.jpg", "logo.png", "logo.webp"],
    fallback_keyword="logo",
)
_BG_PATH = _find_image_file(
    [
        "xpeditemedia_bg.jpeg", "xpeditemedia_bg.jpg", "xpeditemedia_bg.png", "xpeditemedia_bg.webp",
        "studio_bg.jpeg", "studio_bg.jpg", "studio_bg.png", "studio_bg.webp",
        "xpedite_bg.jpeg", "xpedite_bg.png",
    ],
    fallback_keyword="xpedite",
)

_LOGO_URI = _img_to_data_uri(_LOGO_PATH) or _build_xpedite_logo_uri()
_BG_URI = _img_to_data_uri(_BG_PATH) or _build_xpedite_bg_uri()

_canvas_bg = f"""
    background-image:
        linear-gradient(160deg, rgba(5, 8, 20, 0.55) 0%, rgba(12, 18, 34, 0.62) 45%, rgba(10, 28, 42, 0.68) 100%),
        url("{_BG_URI}") !important;
    background-size: cover !important;
    background-position: center center !important;
    background-attachment: fixed !important;
    background-repeat: no-repeat !important;
"""

_sidebar_bg = f"""
    background-image:
        linear-gradient(185deg, rgba(5, 8, 20, 0.94) 0%, rgba(12, 18, 34, 0.95) 50%, rgba(8, 16, 28, 0.97) 100%),
        url("{_BG_URI}") !important;
    background-size: cover !important;
    background-position: center center !important;
    background-repeat: no-repeat !important;
"""

# ---------------------------------------------------------------------------
# Global Design System — Midnight Academy / Digital Integrity Studio
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        font-size: 19px !important;
    }}

    /* Main deep studio canvas */
    .stApp,
    [data-testid="stAppViewContainer"] {{
        {_canvas_bg}
        color: #0f172a;
        min-height: 100vh !important;
    }}

    [data-testid="stAppViewContainer"] > .main,
    [data-testid="stMain"],
    section.main {{
        background: transparent !important;
    }}

    /* Frosted header */
    [data-testid="stHeader"] {{
        background: rgba(5, 8, 20, 0.78) !important;
        backdrop-filter: blur(18px) saturate(1.4) !important;
        border-bottom: 1px solid rgba(99, 102, 241, 0.22) !important;
    }}

    /* Elevated glass workspace shell */
    .block-container {{
        background: linear-gradient(180deg, rgba(255,255,255,0.97) 0%, rgba(248,250,252,0.96) 100%) !important;
        border: 1px solid rgba(255, 255, 255, 0.85) !important;
        border-radius: 24px !important;
        padding: 1.7rem 2.15rem 2.8rem 2.15rem !important;
        margin-top: 1.1rem !important;
        margin-bottom: 2.4rem !important;
        max-width: 1400px !important;
        box-shadow:
            0 24px 60px rgba(2, 6, 23, 0.48),
            0 6px 18px rgba(15, 23, 42, 0.14),
            inset 0 1px 0 rgba(255, 255, 255, 0.95) !important;
        backdrop-filter: blur(14px) !important;
    }}

    /* Typography */
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] div,
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label,
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] div,
    label, p, li, td, th {{
        font-size: 19px !important;
        line-height: 1.5 !important;
    }}

    h1, h2, h3, h4 {{
        font-family: 'Space Grotesk', 'Inter', sans-serif !important;
        color: #0f172a !important;
        letter-spacing: -0.025em;
    }}
    h1 {{ font-size: 32px !important; font-weight: 700 !important; }}
    h2 {{ font-size: 27px !important; font-weight: 700 !important; }}
    h3 {{ font-size: 23px !important; font-weight: 700 !important; }}
    h4 {{ font-size: 20px !important; font-weight: 700 !important; }}

    input, textarea,
    [data-baseweb="input"] input,
    [data-baseweb="textarea"] textarea,
    [data-baseweb="select"],
    [data-baseweb="select"] * {{
        font-size: 19px !important;
        line-height: 1.35 !important;
    }}

    /* Sidebar telemetry */
    [data-testid="stSidebar"] {{
        {_sidebar_bg}
        border-right: 1px solid rgba(99, 102, 241, 0.25) !important;
        min-width: 300px !important;
        box-shadow: 10px 0 36px rgba(2, 6, 23, 0.55) !important;
    }}
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] li {{
        color: #e2e8f0 !important;
        font-size: 17px !important;
        line-height: 1.45 !important;
    }}

    /* Brand header bar — deeper indigo → teal sweep */
    .xm-navbar {{
        background: linear-gradient(125deg, #070b19 0%, #1e1b4b 42%, #134e4a 100%);
        color: #ffffff;
        padding: 1.3rem 1.8rem;
        border-radius: 20px;
        margin-bottom: 1.1rem;
        box-shadow:
            0 16px 40px rgba(15, 23, 42, 0.35),
            inset 0 1px 0 rgba(255, 255, 255, 0.12);
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 1rem;
        border: 1px solid rgba(129, 140, 248, 0.35);
        position: relative;
        overflow: hidden;
    }}
    .xm-navbar::after {{
        content: "";
        position: absolute;
        top: 0; right: 0; bottom: 0; width: 40%;
        background: linear-gradient(90deg, transparent, rgba(20, 184, 166, 0.08));
        pointer-events: none;
    }}
    .xm-brand-title {{
        margin: 0;
        font-family: 'Space Grotesk', sans-serif !important;
        font-size: 30px !important;
        font-weight: 700 !important;
        color: #ffffff !important;
        letter-spacing: -0.03em;
    }}
    .xm-brand-sub {{
        margin: 0.2rem 0 0 0;
        color: #a5b4fc !important;
        font-size: 16px !important;
        font-weight: 500;
    }}
    .xm-status-chip {{
        background: rgba(20, 184, 166, 0.18);
        border: 1px solid rgba(45, 212, 191, 0.5);
        color: #99f6e4 !important;
        padding: 0.45rem 1.05rem;
        border-radius: 999px;
        font-size: 16px !important;
        font-weight: 600;
        box-shadow: 0 0 20px rgba(45, 212, 191, 0.15);
    }}

    /* Horizontal Mode Switcher Radio Bar */
    div[data-testid="stRadio"].xm-mode-switch,
    div[data-testid="stHorizontalBlock"] div[data-testid="stRadio"] > div[role="radiogroup"] {{
        flex-direction: row !important;
    }}
    .st-key-top_nav_workspace div[role="radiogroup"] {{
        display: flex !important;
        flex-direction: row !important;
        gap: 0.75rem !important;
        background: #e2e8f0 !important;
        padding: 0.45rem !important;
        border-radius: 14px !important;
        border: 1px solid #cbd5e1 !important;
        margin-bottom: 0.75rem !important;
    }}
    .st-key-top_nav_workspace div[role="radiogroup"] label {{
        flex: 1 !important;
        justify-content: center !important;
        background: transparent !important;
        border: 1px solid transparent !important;
        border-radius: 10px !important;
        padding: 0.55rem 1rem !important;
        margin: 0 !important;
        font-weight: 700 !important;
        color: #334155 !important;
        transition: all 0.2s ease !important;
    }}
    .st-key-top_nav_workspace div[role="radiogroup"] label:has(input:checked) {{
        background: #ffffff !important;
        color: #312e81 !important;
        border-color: #c7d2fe !important;
        box-shadow: 0 3px 10px rgba(49, 46, 129, 0.14) !important;
    }}

    /* Surface cards */
    div[data-testid="stForm"],
    div[data-testid="stExpander"] {{
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 18px !important;
        box-shadow: 0 6px 22px rgba(15, 23, 42, 0.06) !important;
        padding: 0.55rem !important;
    }}
    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary p {{
        font-size: 19px !important;
        font-weight: 600 !important;
        color: #0f172a !important;
    }}

    /* Underline tabs with indigo accent */
    .stTabs [data-baseweb="tab-list"] {{
        background: transparent !important;
        border-bottom: 2px solid #e2e8f0 !important;
        padding: 0 0.2rem !important;
        gap: 0.3rem !important;
        flex-wrap: wrap !important;
    }}
    .stTabs [data-baseweb="tab"],
    .stTabs [data-baseweb="tab"] p {{
        border-radius: 12px 12px 0 0 !important;
        padding: 0.65rem 1.1rem !important;
        font-size: 18px !important;
        font-weight: 600 !important;
        color: #64748b !important;
        background: transparent !important;
        border-bottom: 3px solid transparent !important;
        transition: all 0.2s ease !important;
    }}
    .stTabs [aria-selected="true"],
    .stTabs [aria-selected="true"] p {{
        background: linear-gradient(180deg, #eef2ff 0%, #e0e7ff 100%) !important;
        color: #312e81 !important;
        border-bottom: 3px solid #4f46e5 !important;
    }}
    .stTabs [data-baseweb="tab-highlight"] {{
        background-color: #4f46e5 !important;
        height: 3px !important;
    }}

    /* Cards & tiles */
    .ui-card {{
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 18px;
        padding: 1.4rem 1.55rem;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
        margin-bottom: 0.95rem;
    }}
    .ui-card-accent {{
        border-left: 5px solid #4f46e5;
        background: linear-gradient(165deg, #ffffff 0%, #f5f3ff 100%);
    }}
    .ui-card-teal {{
        border-top: 4px solid #0d9488;
        background: #ffffff;
    }}
    .ui-card-dark {{
        background: linear-gradient(135deg, #0b1120 0%, #1e1b4b 50%, #134e4a 100%);
        color: #f8fafc;
        border-radius: 18px;
        padding: 1.2rem 1.55rem;
        margin-bottom: 1rem;
        border: 1px solid rgba(129, 140, 248, 0.3);
        box-shadow: 0 12px 32px rgba(15, 23, 42, 0.3);
    }}

    /* Step tiles */
    .step-tile {{
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        border-left: 4px solid #0d9488;
        border-radius: 16px;
        padding: 1.1rem 1.2rem;
        height: 100%;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }}
    .step-tile:hover {{
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.1);
    }}
    .step-num {{
        display: inline-block;
        background: linear-gradient(135deg, #ccfbf1, #99f6e4);
        color: #0f766e;
        font-weight: 800;
        font-size: 15px !important;
        padding: 0.18rem 0.7rem;
        border-radius: 999px;
        margin-bottom: 0.45rem;
    }}

    /* KPI tiles */
    .kpi-tile {{
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        border-left: 5px solid #4f46e5;
        border-radius: 16px;
        padding: 1rem 1.25rem;
        box-shadow: 0 5px 18px rgba(15, 23, 42, 0.06);
    }}
    .kpi-label {{
        font-size: 15px !important;
        color: #64748b;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}
    .kpi-value {{
        font-family: 'Space Grotesk', sans-serif !important;
        font-size: 28px !important;
        font-weight: 700;
        color: #0f172a;
        margin-top: 0.25rem;
    }}

    /* Question stage */
    .q-stage-card {{
        background: linear-gradient(165deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        border-left: 6px solid #4f46e5;
        border-radius: 18px;
        padding: 1.5rem 1.75rem;
        box-shadow: 0 12px 32px rgba(15, 23, 42, 0.08);
        margin-bottom: 1.1rem;
    }}
    .q-badge {{
        display: inline-block;
        background: linear-gradient(135deg, #eef2ff, #e0e7ff);
        color: #312e81;
        font-size: 16px !important;
        font-weight: 700;
        padding: 0.3rem 0.95rem;
        border-radius: 10px;
        margin-bottom: 0.8rem;
        border: 1px solid #c7d2fe;
    }}
    .cbt-question {{
        font-size: 24px !important;
        font-weight: 700 !important;
        color: #0f172a !important;
        line-height: 1.45;
        margin-bottom: 0.2rem;
    }}

    /* MCQ Answer Option Tiles */
    div[data-testid="stRadio"] > div[role="radiogroup"] label {{
        background: #f8fafc !important;
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 12px !important;
        padding: 0.75rem 1.1rem !important;
        margin-bottom: 0.55rem !important;
        transition: all 0.16s ease !important;
    }}
    div[data-testid="stRadio"] > div[role="radiogroup"] label:hover {{
        background: #eef2ff !important;
        border-color: #4f46e5 !important;
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.12) !important;
    }}
    div[data-testid="stRadio"] label,
    div[data-testid="stRadio"] label p,
    div[data-testid="stRadio"] label span {{
        font-size: 20px !important;
        color: #0f172a !important;
        font-weight: 500 !important;
    }}

    /* Buttons */
    button, button p, button span {{
        font-size: 18px !important;
        line-height: 1.25 !important;
    }}
    button[kind="primary"] {{
        background: linear-gradient(135deg, #4f46e5 0%, #3730a3 100%) !important;
        border-color: #3730a3 !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        min-height: 48px !important;
        box-shadow: 0 6px 18px rgba(79, 70, 229, 0.35) !important;
        transition: all 0.2s ease !important;
    }}
    button[kind="primary"]:hover {{
        background: linear-gradient(135deg, #6366f1 0%, #4338ca 100%) !important;
        border-color: #4338ca !important;
        transform: translateY(-2px);
        box-shadow: 0 8px 22px rgba(79, 70, 229, 0.42) !important;
    }}
    button[kind="secondary"] {{
        border-radius: 12px !important;
        border-color: #e2e8f0 !important;
        color: #1e293b !important;
        font-weight: 600 !important;
        min-height: 48px !important;
        background: #ffffff !important;
    }}
    button[kind="secondary"]:hover {{
        background: #f1f5f9 !important;
        border-color: #6366f1 !important;
        color: #312e81 !important;
    }}

    /* 10-Column Compact Question Stepper Strip */
    div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(10)) button,
    div[data-testid="stHorizontalBlock"]:has(> div[data-testid="column"]:nth-child(10)) button {{
        height: 34px !important;
        min-height: 34px !important;
        padding: 0 2px !important;
        border-radius: 8px !important;
        margin-bottom: 4px !important;
    }}
    div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(10)) button p,
    div[data-testid="stHorizontalBlock"]:has(> div[data-testid="column"]:nth-child(10)) button p {{
        font-size: 13px !important;
        font-weight: 700 !important;
    }}

    /* Results certificate */
    .results-sheet {{
        border: 2px solid #312e81;
        padding: 2.1rem;
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%) !important;
        color: #0f172a;
        border-radius: 18px;
        box-shadow: 0 16px 40px rgba(15, 23, 42, 0.12);
        font-size: 19px !important;
        position: relative;
        overflow: hidden;
    }}
    .results-sheet::before {{
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 9px;
        background: linear-gradient(90deg, #4f46e5, #7c3aed, #0ea5e9, #0d9488);
    }}
    .results-sheet h2 {{
        margin-top: 0.45rem;
        color: #1e1b4b !important;
        border-bottom: 2px solid #e2e8f0;
        padding-bottom: 0.65rem;
        font-size: 26px !important;
    }}
    .results-sheet td, .results-sheet p {{
        font-size: 19px !important;
    }}
    .grade-badge {{
        display: inline-block;
        padding: 0.32rem 1.1rem;
        border-radius: 10px;
        font-weight: 800;
        font-size: 24px !important;
        background: linear-gradient(135deg, #ccfbf1, #99f6e4);
        color: #0f766e;
        border: 2px solid #14b8a6;
    }}

    /* ==================================================================
       MOBILE / TABLET RESPONSIVE
       ================================================================== */
    @media (max-width: 900px) {{
        html, body, [class*="css"] {{ font-size: 15px !important; }}
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li,
        [data-testid="stMarkdownContainer"] div,
        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p,
        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] label,
        [data-testid="stAlert"] p,
        [data-testid="stAlert"] div,
        label, p, li, td, th {{
            font-size: 15px !important;
            line-height: 1.4 !important;
        }}
        h1 {{ font-size: 24px !important; }}
        h2 {{ font-size: 21px !important; }}
        h3 {{ font-size: 18px !important; }}
        h4 {{ font-size: 17px !important; }}
        .xm-brand-title {{ font-size: 21px !important; }}
        .xm-brand-sub {{ font-size: 13px !important; }}
        .xm-status-chip {{ font-size: 13px !important; }}
        .cbt-question {{ font-size: 18px !important; }}
        .kpi-value {{ font-size: 22px !important; }}
        .kpi-label {{ font-size: 12px !important; }}
        .block-container {{
            padding: 0.9rem 0.75rem 1.4rem 0.75rem !important;
            border-radius: 14px !important;
        }}
        button, button p, button span {{ font-size: 14px !important; }}
        div[data-testid="stRadio"] label,
        div[data-testid="stRadio"] label p,
        div[data-testid="stRadio"] label span {{
            font-size: 15px !important;
        }}
        div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(10)) button,
        div[data-testid="stHorizontalBlock"]:has(> div[data-testid="column"]:nth-child(10)) button {{
            height: 28px !important;
            min-height: 28px !important;
        }}
        div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(10)) button p,
        div[data-testid="stHorizontalBlock"]:has(> div[data-testid="column"]:nth-child(10)) button p {{
            font-size: 11px !important;
        }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Paths & defaults
# ---------------------------------------------------------------------------
DATA_DIR = Path(__file__).parent / "data"
BANK_FILE = DATA_DIR / "question_bank.json"
SETTINGS_FILE = DATA_DIR / "settings.json"
STUDENTS_FILE = DATA_DIR / "students.json"
SUBMISSIONS_FILE = DATA_DIR / "submissions.json"
IMAGE_DIR = DATA_DIR / "images"
PASSPORT_DIR = IMAGE_DIR / "passports"
DATA_DIR.mkdir(exist_ok=True)
IMAGE_DIR.mkdir(exist_ok=True)
PASSPORT_DIR.mkdir(exist_ok=True)

SCIENCE_SUBJECTS = [
    "Mathematics",
    "Further Mathematics",
    "English Language",
    "Physics",
    "Chemistry",
    "Biology",
    "Agricultural Science",
    "Geography",
    "Computer Studies / ICT",
    "Technical Drawing",
    "Basic Science",
    "Basic Technology",
]
COMMERCIAL_SUBJECTS = [
    "Economics",
    "Commerce",
    "Financial Accounting",
    "Business Studies",
    "Office Practice",
    "Marketing",
    "Insurance",
    "Store Management",
    "Government",
    "Civic Education",
    "Book Keeping",
]
ALL_SUBJECTS = SCIENCE_SUBJECTS + COMMERCIAL_SUBJECTS

DEFAULT_PASSWORD_HASH = hashlib.sha256(b"teacher123").hexdigest()

DEFAULT_BANK = {
    "JSS1 Digital Technology": [
        {
            "type": "mcq",
            "question": "Which part of a computer is often called the brain of the computer?",
            "options": {
                "A": "Monitor",
                "B": "Central Processing Unit (CPU)",
                "C": "Keyboard",
                "D": "Mouse",
            },
            "answer": "B",
            "explanation": "The CPU processes instructions and controls computer operations.",
        },
        {
            "type": "mcq",
            "question": "Which of these is an example of computer hardware?",
            "options": {
                "A": "Microsoft Word",
                "B": "Windows Operating System",
                "C": "Keyboard",
                "D": "Paint Application",
            },
            "answer": "C",
            "explanation": "A keyboard is a physical component, so it is hardware.",
        },
        {
            "type": "theory",
            "question": "Explain two clear differences between computer hardware and software.",
            "options": {},
            "answer": "",
            "explanation": "Hardware is physical; software refers to instructions and programs.",
        },
    ],
}

DEFAULT_SETTINGS = {
    "password_hash": DEFAULT_PASSWORD_HASH,
    "exam_durations": {},
    "default_duration_minutes": 30,
    "grade_boundaries": {"A": 70, "B": 60, "C": 50, "D": 40, "E": 30, "F": 0},
    "require_student_code": True,
}


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------
def save_bank(bank_data: dict) -> None:
    BANK_FILE.write_text(json.dumps(bank_data, indent=2, ensure_ascii=False), encoding="utf-8")


def load_bank() -> dict:
    if BANK_FILE.exists():
        try:
            data = json.loads(BANK_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                for qs in data.values():
                    for q in qs:
                        if "type" not in q:
                            q["type"] = "theory" if not q.get("options") else "mcq"
                return data
        except (json.JSONDecodeError, OSError):
            st.warning("The saved question bank could not be read. Using default sample questions.")
    save_bank(DEFAULT_BANK)
    return json.loads(json.dumps(DEFAULT_BANK))


def save_settings(settings_data: dict) -> None:
    SETTINGS_FILE.write_text(json.dumps(settings_data, indent=2), encoding="utf-8")


def load_settings() -> dict:
    if SETTINGS_FILE.exists():
        try:
            data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                merged = {**DEFAULT_SETTINGS, **data}
                merged["grade_boundaries"] = {
                    **DEFAULT_SETTINGS["grade_boundaries"],
                    **data.get("grade_boundaries", {}),
                }
                if not merged.get("default_duration_minutes"):
                    merged["default_duration_minutes"] = 30
                return merged
        except (json.JSONDecodeError, OSError):
            pass
    save_settings(DEFAULT_SETTINGS)
    return json.loads(json.dumps(DEFAULT_SETTINGS))


def load_students() -> list:
    if STUDENTS_FILE.exists():
        try:
            data = json.loads(STUDENTS_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
        except (json.JSONDecodeError, OSError):
            pass
    return []


def save_students(students_list: list) -> None:
    STUDENTS_FILE.write_text(json.dumps(students_list, indent=2, ensure_ascii=False), encoding="utf-8")


def load_submissions() -> list:
    if SUBMISSIONS_FILE.exists():
        try:
            data = json.loads(SUBMISSIONS_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
        except (json.JSONDecodeError, OSError):
            pass
    return []


def save_submissions(subs: list) -> None:
    SUBMISSIONS_FILE.write_text(json.dumps(subs, indent=2, ensure_ascii=False), encoding="utf-8")


def hash_password(plain: str) -> str:
    return hashlib.sha256(plain.encode("utf-8")).hexdigest()


def check_password(plain: str, stored_hash: str) -> bool:
    return hash_password(plain) == stored_hash


def generate_access_code(existing_codes: set) -> str:
    alphabet = string.ascii_uppercase + string.digits
    for _ in range(50):
        code = "".join(random.choices(alphabet, k=8))
        if code not in existing_codes:
            return code
    return uuid.uuid4().hex[:8].upper()


# ---------------------------------------------------------------------------
# Question utilities
# ---------------------------------------------------------------------------
def normalize_answer(value) -> str:
    return str(value).strip().upper().replace("OPTION ", "")


def is_mcq(q: dict) -> bool:
    return q.get("type", "mcq") != "theory" and bool(q.get("options"))


def row_to_question(row) -> dict:
    question_text = str(row.get("question", "")).strip()
    if not question_text and "question_text" in row:
        question_text = str(row.get("question_text", "")).strip()

    qtype = str(row.get("type", "mcq")).strip().lower()
    if qtype not in {"mcq", "theory"}:
        qtype = "mcq"

    explanation = str(row.get("explanation", "")).strip()
    if explanation.lower() == "nan":
        explanation = ""
    image_url = str(row.get("image_url", "")).strip()
    if image_url.lower() == "nan":
        image_url = ""

    if qtype == "theory":
        q = {
            "type": "theory",
            "question": question_text,
            "options": {},
            "answer": "",
            "explanation": explanation,
        }
        if not question_text:
            raise ValueError("Theory question text cannot be blank.")
    else:
        options = {
            "A": str(row.get("option_a", "")).strip(),
            "B": str(row.get("option_b", "")).strip(),
            "C": str(row.get("option_c", "")).strip(),
            "D": str(row.get("option_d", "")).strip(),
        }
        answer = normalize_answer(row.get("correct_answer", ""))
        if not question_text or any(not v or v.lower() == "nan" for v in options.values()):
            raise ValueError("Every MCQ row must contain a question and all four options.")
        if answer not in {"A", "B", "C", "D"}:
            raise ValueError("correct_answer must be A, B, C, or D for MCQ.")
        q = {
            "type": "mcq",
            "question": question_text,
            "options": options,
            "answer": answer,
            "explanation": explanation,
        }
    if image_url:
        q["image_url"] = image_url
    return q


def questions_to_dataframe(bank_data: dict) -> pd.DataFrame:
    rows = []
    for exam, questions in bank_data.items():
        for q in questions:
            opts = q.get("options") or {}
            rows.append(
                {
                    "exam": exam,
                    "type": q.get("type", "mcq"),
                    "question": q.get("question", ""),
                    "option_a": opts.get("A", ""),
                    "option_b": opts.get("B", ""),
                    "option_c": opts.get("C", ""),
                    "option_d": opts.get("D", ""),
                    "correct_answer": q.get("answer", ""),
                    "explanation": q.get("explanation", ""),
                    "image_url": q.get("image_url") or q.get("image_path") or "",
                }
            )
    return pd.DataFrame(
        rows,
        columns=[
            "exam", "type", "question", "option_a", "option_b", "option_c", "option_d",
            "correct_answer", "explanation", "image_url",
        ],
    )


def save_uploaded_image(uploaded_file, subfolder: str | None = None) -> str | None:
    if uploaded_file is None:
        return None
    suffix = Path(uploaded_file.name).suffix.lower()
    if suffix not in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}:
        suffix = ".png"
    safe_name = f"{uuid.uuid4().hex}{suffix}"
    folder = IMAGE_DIR
    rel = "data/images"
    if subfolder:
        folder = IMAGE_DIR / subfolder
        folder.mkdir(parents=True, exist_ok=True)
        rel = f"data/images/{subfolder}"
    dest = folder / safe_name
    dest.write_bytes(uploaded_file.getvalue())
    return f"{rel}/{safe_name}"


def save_passport_photo(uploaded_file) -> str | None:
    return save_uploaded_image(uploaded_file, subfolder="passports")


def passport_data_uri(photo_path: str | None) -> str:
    if not photo_path:
        return ""
    p = Path(photo_path)
    if not p.is_absolute():
        p = Path(__file__).parent / photo_path
    if not p.exists():
        return ""
    mime = "image/jpeg"
    if p.suffix.lower() == ".png":
        mime = "image/png"
    elif p.suffix.lower() in {".gif"}:
        mime = "image/gif"
    elif p.suffix.lower() in {".webp"}:
        mime = "image/webp"
    data = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def resolve_image_source(q: dict):
    path = q.get("image_path") or ""
    url = q.get("image_url") or ""
    if path:
        p = Path(path)
        if not p.is_absolute():
            p = Path(__file__).parent / path
        if p.exists():
            return str(p)
    if url and re.match(r"^https?://", url, re.I):
        return url
    if url and Path(url).exists():
        return url
    return None


def show_question_image(q: dict, caption: str = "Question diagram") -> None:
    src = resolve_image_source(q)
    if not src:
        return
    try:
        st.image(src, caption=caption, use_container_width=True)
    except Exception:
        try:
            st.image(src, caption=caption)
        except Exception:
            st.caption(f"(Image could not be loaded: {src})")


def assign_grade(percent: float, boundaries: dict) -> str:
    ordered = sorted(boundaries.items(), key=lambda x: -x[1])
    for letter, threshold in ordered:
        if percent >= threshold:
            return letter
    return "F"


def find_student_by_code(students_list: list, code: str) -> dict | None:
    code = code.strip().upper()
    for s in students_list:
        if s.get("code", "").upper() == code:
            return s
    return None


# ---------------------------------------------------------------------------
# Session bootstrap
# ---------------------------------------------------------------------------
if "bank" not in st.session_state:
    st.session_state.bank = load_bank()
if "settings" not in st.session_state:
    st.session_state.settings = load_settings()
if "students" not in st.session_state:
    st.session_state.students = load_students()
if "exam_attempt" not in st.session_state:
    st.session_state.exam_attempt = None
if "teacher_authenticated" not in st.session_state:
    st.session_state.teacher_authenticated = False
if "student_session" not in st.session_state:
    st.session_state.student_session = None

bank = st.session_state.bank
settings = st.session_state.settings
students = st.session_state.students

# ---------------------------------------------------------------------------
# Collapsible Telemetry Sidebar (Status & Quick Metrics)
# ---------------------------------------------------------------------------
with st.sidebar:
    if _LOGO_URI:
        st.markdown(
            f"""
            <div style="text-align:center; padding: 0.5rem 0 0.9rem 0;">
                <img src="{_LOGO_URI}" alt="xpediteMedia Logo"
                     style="width:78px; height:78px; object-fit:cover; border-radius:18px;
                            border:2px solid rgba(129,140,248,0.45); box-shadow:0 8px 24px rgba(79,70,229,0.35);" />
                <div style="font-weight:700; font-size:21px; margin-top:0.6rem; color:#ffffff; letter-spacing:-0.02em;">
                    xpediteMedia
                </div>
                <div style="font-size:14px; color:#94a3b8; margin-top:0.15rem;">
                    IT Solutions · CBT Telemetry
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div style="padding:0.5rem 0 0.9rem 0; text-align:center;">
                <div style="font-weight:700; font-size:21px; color:#ffffff;">◈ xpediteMedia</div>
                <div style="font-size:14px; color:#94a3b8;">IT Solutions · CBT Telemetry</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.divider()
    if st.session_state.student_session:
        s_sess = st.session_state.student_session
        st.markdown(
            f"""
            <div style="background:rgba(20,184,166,0.16); border:1px solid rgba(45,212,191,0.45);
                        border-radius:12px; padding:0.85rem;">
                <div style="font-weight:700; color:#5eead4;">● Active Candidate</div>
                <div style="margin-top:0.25rem; font-weight:600; color:#ffffff;">{s_sess['name']}</div>
                <div style="color:#cbd5e1;">{s_sess['exam']}</div>
                <div style="color:#94a3b8; margin-top:0.2rem;">Code: {s_sess['code']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    elif st.session_state.teacher_authenticated:
        st.markdown(
            """
            <div style="background:rgba(99,102,241,0.2); border:1px solid rgba(129,140,248,0.45);
                        border-radius:12px; padding:0.85rem;">
                <div style="font-weight:700; color:#a5b4fc;">● Admin Session Active</div>
                <div style="color:#f8fafc; margin-top:0.2rem;">
                    Full administrative studio unlocked
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div style="background:rgba(255,255,255,0.05); border:1px solid rgba(148,163,184,0.2);
                        border-radius:12px; padding:0.85rem; color:#cbd5e1;">
                <strong>xpediteMedia CBT</strong><br/>
                Access-Code Controlled Examination &amp; Integrity Suite
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.divider()
    st.markdown(
        f"""
        <div style="color:#cbd5e1; line-height:1.7;">
            <div>📚 <strong>Active Exams:</strong> {len(bank)}</div>
            <div>❓ <strong>Bank Items:</strong> {sum(len(qs) for qs in bank.values())}</div>
            <div>🔑 <strong>Issued Codes:</strong> {len(students)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Top Architectural Brand Header + Horizontal Workspace Switcher
# ---------------------------------------------------------------------------
if st.session_state.student_session:
    _status_label = f"● Candidate: {st.session_state.student_session['name']}"
elif st.session_state.teacher_authenticated:
    _status_label = "● Teacher Studio Unlocked"
else:
    _status_label = "● Ready for Access Code"

_logo_inline = (
    f'<img src="{_LOGO_URI}" style="height:52px;width:52px;object-fit:cover;border-radius:14px;border:1.5px solid rgba(129,140,248,0.45);box-shadow:0 4px 14px rgba(79,70,229,0.25);" />'
    if _LOGO_URI else '<div style="height:52px;width:52px;border-radius:14px;background:linear-gradient(135deg,#4f46e5,#0d9488);display:flex;align-items:center;justify-content:center;font-size:24px;color:#fff;font-weight:700;">◈</div>'
)

st.markdown(
    f"""
    <div class="xm-navbar">
        <div style="display:flex; align-items:center; gap:1rem;">
            {_logo_inline}
            <div>
                <h1 class="xm-brand-title">xpediteMedia CBT</h1>
                <p class="xm-brand-sub">IT Solutions · Digital Assessment &amp; Integrity Studio</p>
            </div>
        </div>
        <div class="xm-status-chip">{_status_label}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

nav_choice = st.radio(
    "Workspace",
    [
        "🎓 Student Exam Portal",
        "🛠️ Teacher Studio",
    ],
    horizontal=True,
    label_visibility="collapsed",
    key="top_nav_workspace",
)


# ===========================================================================
# VIEW 1: STUDENT EXAM PORTAL
# ===========================================================================
if nav_choice == "🎓 Student Exam Portal":
    # ---- Not logged in: Top 3-Step Briefing + Centered Sign-In Dock ----
    if st.session_state.student_session is None:
        s1, s2, s3 = st.columns(3, gap="medium")
        with s1:
            st.markdown(
                """
                <div class="step-tile">
                    <span class="step-num">STEP 01 · UNLOCK</span>
                    <h4 style="margin:0.2rem 0;">Single-Use Access Code</h4>
                    <p style="color:#475569; margin:0;">
                        Sign in with your teacher-issued 8-character code. Your code locks automatically upon submission.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with s2:
            st.markdown(
                """
                <div class="step-tile">
                    <span class="step-num">STEP 02 · INTEGRITY</span>
                    <h4 style="margin:0.2rem 0;">Live Timer &amp; Tab Monitor</h4>
                    <p style="color:#475569; margin:0;">
                        Exam submits automatically when time expires, or if you leave the exam tab for <strong>30 consecutive seconds</strong>.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with s3:
            st.markdown(
                """
                <div class="step-tile">
                    <span class="step-num">STEP 03 · RESULTS</span>
                    <h4 style="margin:0.2rem 0;">Instant Objective Grading</h4>
                    <p style="color:#475569; margin:0;">
                        Jump freely via the Question Stepper. MCQ grades display immediately; theory scripts go to your teacher.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.write("")
        _, login_center, _ = st.columns([0.75, 1.7, 0.75])
        with login_center:
            st.markdown(
                """
                <div class="ui-card ui-card-accent">
                    <div class="q-badge">Candidate Portal</div>
                    <h3 style="margin-top:0.15rem;">Enter Examination Access Code</h3>
                    <p style="color:#475569; margin-bottom:0;">
                        Welcome to the xpediteMedia Computer-Based Testing portal. Enter your 8-character code below to load your paper.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            login_code = st.text_input(
                "Access Code",
                key="login_code",
                placeholder="e.g. A7K2M9QX",
            )
            if st.button("Unlock Examination →", type="primary", use_container_width=True, key="student_login_btn"):
                stu = find_student_by_code(students, login_code or "")
                if not stu:
                    st.error("Invalid access code. Please confirm your access code with your teacher.")
                elif stu.get("completed"):
                    st.error(
                        f"This code has already been used to complete **{stu.get('exam')}**. "
                        "Please speak with your teacher if you require a retake or reset."
                    )
                elif stu.get("exam") not in bank or not bank.get(stu.get("exam")):
                    st.error(f"The examination '{stu.get('exam')}' linked to this code is currently unavailable.")
                else:
                    st.session_state.student_session = {
                        "code": stu["code"],
                        "name": stu["name"],
                        "class": stu.get("class", ""),
                        "exam": stu["exam"],
                    }
                    st.session_state.exam_attempt = None
                    st.success(f"Welcome, {stu['name']}!")
                    st.rerun()

    # ---- Logged in ----
    else:
        sess = st.session_state.student_session
        chosen_exam = sess["exam"]
        if chosen_exam not in bank or not bank[chosen_exam]:
            st.error("The selected examination is currently unavailable in the bank.")
            if st.button("Log out", key="student_logout_no_exam"):
                st.session_state.student_session = None
                st.session_state.exam_attempt = None
                st.rerun()
        else:
            questions = bank[chosen_exam]
            duration_min = settings.get("exam_durations", {}).get(
                chosen_exam, settings.get("default_duration_minutes", 30)
            )
            if not duration_min or duration_min <= 0:
                duration_min = settings.get("default_duration_minutes", 30) or 30

            # Candidate HUD Header
            bar_l, bar_r = st.columns([4.5, 1])
            with bar_l:
                cls_display = f" · {sess['class']}" if sess.get("class") else ""
                st.markdown(
                    f"""
                    <div class="ui-card-dark" style="margin-bottom:0.75rem;">
                        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.75rem;">
                            <div>
                                <div style="font-size:15px; color:#5eead4; font-weight:600; text-transform:uppercase; letter-spacing:0.05em;">
                                    Active Candidate Session
                                </div>
                                <div style="font-size:25px; font-weight:700; color:#ffffff;">
                                    {sess['name']}
                                    <span style="font-weight:400; color:#cbd5e1; font-size:20px;">{cls_display}</span>
                                </div>
                            </div>
                            <div style="display:flex; gap:0.6rem; flex-wrap:wrap;">
                                <span class="xm-status-chip">📄 {chosen_exam}</span>
                                <span class="xm-status-chip">🔑 {sess['code']}</span>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with bar_r:
                st.write("")
                if st.button("Sign Out", use_container_width=True, key="student_logout_header"):
                    st.session_state.student_session = None
                    st.session_state.exam_attempt = None
                    st.rerun()

            # Initialize attempt
            if (
                st.session_state.exam_attempt is None
                or st.session_state.exam_attempt.get("exam") != chosen_exam
                or st.session_state.exam_attempt.get("student_code") != sess["code"]
            ):
                st.session_state.exam_attempt = {
                    "exam": chosen_exam,
                    "student_code": sess["code"],
                    "index": 0,
                    "answers": {},
                    "finished": False,
                    "order": list(range(len(questions))),
                    "started_at": None,
                    "duration_seconds": duration_min * 60,
                    "student_name": sess["name"],
                    "student_class": sess.get("class", ""),
                    "auto_submitted": False,
                }

            attempt = st.session_state.exam_attempt
            if len(attempt["order"]) != len(questions):
                attempt["order"] = list(range(len(questions)))
                attempt["index"] = 0
                st.session_state.exam_attempt = attempt

            # ---- Pre-Start Lobby ----
            if attempt["started_at"] is None and not attempt["finished"]:
                n_mcq = sum(1 for q in questions if is_mcq(q))
                n_th = len(questions) - n_mcq

                k1, k2, k3 = st.columns(3)
                with k1:
                    st.markdown(
                        f'<div class="kpi-tile"><div class="kpi-label">Total Questions</div>'
                        f'<div class="kpi-value">{len(questions)}</div></div>',
                        unsafe_allow_html=True,
                    )
                with k2:
                    st.markdown(
                        f'<div class="kpi-tile"><div class="kpi-label">Paper Structure</div>'
                        f'<div class="kpi-value">{n_mcq} MCQ · {n_th} Theory</div></div>',
                        unsafe_allow_html=True,
                    )
                with k3:
                    t_str = f"{duration_min} mins" if duration_min else "Untimed"
                    st.markdown(
                        f'<div class="kpi-tile"><div class="kpi-label">Time Allocation</div>'
                        f'<div class="kpi-value">{t_str}</div></div>',
                        unsafe_allow_html=True,
                    )

                st.write("")
                st.info("Click **Start Exam Now** when you are ready. The countdown timer and tab integrity monitor begin immediately.")
                if st.button("▶ Start Exam Now", type="primary", use_container_width=True, key="start_exam_btn"):
                    attempt["started_at"] = datetime.now(timezone.utc).isoformat()
                    attempt["duration_seconds"] = duration_min * 60 if duration_min else 30 * 60
                    for s in students:
                        if s.get("code") == sess["code"]:
                            s["started"] = True
                            break
                    save_students(students)
                    st.session_state.students = students
                    st.rerun()

            # ---- Active Exam Workspace (Zero Nested Columns) ----
            elif not attempt["finished"]:
                if attempt.get("duration_seconds", 0) <= 0 and duration_min > 0:
                    attempt["duration_seconds"] = duration_min * 60

                # Server-side timer expiry check
                remaining_seconds = None
                if attempt.get("duration_seconds", 0) > 0 and attempt.get("started_at"):
                    try:
                        started = datetime.fromisoformat(attempt["started_at"])
                        if started.tzinfo is None:
                            started = started.replace(timezone=timezone.utc)
                        elapsed = (datetime.now(timezone.utc) - started).total_seconds()
                        remaining_seconds = max(0.0, attempt["duration_seconds"] - elapsed)
                        if remaining_seconds <= 0:
                            attempt["finished"] = True
                            attempt["auto_submitted"] = True
                            st.rerun()
                    except Exception:
                        remaining_seconds = float(attempt["duration_seconds"])

                total_questions = len(questions)
                idx = attempt["index"]
                q_index = attempt["order"][idx]
                q = questions[q_index]
                answered_count = sum(
                    1 for i in range(total_questions) if str(attempt["answers"].get(i, "")).strip()
                )
                unanswered = total_questions - answered_count

                # 1. Top Command Deck Row (Timer | Sync | Progress | Submit)
                c_timer, c_sync, c_prog, c_sub = st.columns([2.2, 0.85, 1.85, 1.2])
                with c_timer:
                    if remaining_seconds is not None:
                        mins, secs = divmod(int(remaining_seconds), 60)
                        timer_component_html = f"""
                        <!DOCTYPE html>
                        <html>
                        <head>
                          <meta charset="utf-8">
                          <style>
                            * {{
                              box-sizing: border-box;
                              margin: 0;
                              padding: 0;
                              font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                            }}
                            body {{ background: transparent; overflow: hidden; }}
                            .timer-card {{
                              background: #0f172a;
                              border: 2px solid #4f46e5;
                              border-radius: 12px;
                              padding: 0.6rem 1rem;
                              color: #f8fafc;
                              display: flex;
                              align-items: center;
                              justify-content: space-between;
                            }}
                            .timer-label {{
                              font-size: 18px;
                              color: #a5b4fc;
                              font-weight: 700;
                            }}
                            .timer-digits {{
                              font-size: 28px;
                              font-weight: 800;
                              color: #2dd4bf;
                              font-variant-numeric: tabular-nums;
                            }}
                            .timer-card.danger {{
                              background: #7f1d1d !important;
                              border-color: #ef4444 !important;
                              animation: pulseDanger 1s infinite alternate;
                            }}
                            .timer-card.danger .timer-digits {{ color: #ffffff !important; }}
                            .timer-card.danger .timer-label {{ color: #fecaca !important; }}
                            @keyframes pulseDanger {{
                              from {{ opacity: 1; }}
                              to {{ opacity: 0.72; }}
                            }}
                          </style>
                        </head>
                        <body>
                          <div id="live-timer-display" class="timer-card{' danger' if remaining_seconds < 60 else ''}">
                            <span class="timer-label">⏱ Time Left</span>
                            <span id="timer-val" class="timer-digits">{mins:02d}:{secs:02d}</span>
                          </div>
                          <script>
                            (function() {{
                              var targetTime = Date.now() + ({int(remaining_seconds)} * 1000);
                              var card = document.getElementById("live-timer-display");
                              var val = document.getElementById("timer-val");
                              function pad(n) {{ return (n < 10 ? "0" : "") + n; }}
                              function tick() {{
                                var diff = Math.max(0, Math.round((targetTime - Date.now()) / 1000));
                                var m = Math.floor(diff / 60);
                                var s = diff % 60;
                                val.textContent = pad(m) + ":" + pad(s);
                                if (diff <= 60) {{
                                  card.className = "timer-card danger";
                                }} else {{
                                  card.className = "timer-card";
                                }}
                                if (diff <= 0) {{
                                  clearInterval(iv);
                                  val.textContent = "00:00";
                                  setTimeout(function() {{
                                    try {{
                                      var buttons = window.parent.document.querySelectorAll("button");
                                      for (var i = 0; i < buttons.length; i++) {{
                                        var txt = (buttons[i].innerText || buttons[i].textContent || "").trim();
                                        if (txt.indexOf("Finish exam") !== -1 || txt.indexOf("Submit exam") !== -1 || txt.indexOf("Yes, submit") !== -1) {{
                                          buttons[i].click();
                                          return;
                                        }}
                                      }}
                                      window.parent.location.reload();
                                    }} catch(e) {{
                                      window.parent.location.reload();
                                    }}
                                  }}, 500);
                                }}
                              }}
                              tick();
                              var iv = setInterval(tick, 1000);
                            }})();
                          </script>
                        </body>
                        </html>
                        """
                        components.html(timer_component_html, height=78)
                    else:
                        st.info("⏱ Untimed Exam")

                with c_sync:
                    if remaining_seconds is not None:
                        if st.button("🔄 Sync", key="refresh_timer", use_container_width=True, help="Sync timer with server"):
                            st.rerun()

                with c_prog:
                    st.progress(answered_count / total_questions if total_questions else 0)
                    st.caption(f"**{answered_count} / {total_questions}** answered · {unanswered} pending")

                with c_sub:
                    if st.button("Submit exam", type="primary", use_container_width=True, key="submit_btn"):
                        if unanswered:
                            st.session_state["confirm_submit"] = True
                        else:
                            attempt["finished"] = True
                            st.rerun()

                if st.session_state.get("confirm_submit"):
                    st.warning(f"{unanswered} question(s) still unanswered. Submit examination anyway?")
                    y, n = st.columns(2)
                    with y:
                        if st.button("Yes, submit", type="primary", use_container_width=True, key="confirm_submit_yes"):
                            attempt["finished"] = True
                            st.session_state["confirm_submit"] = False
                            st.rerun()
                    with n:
                        if st.button("Continue answering", use_container_width=True, key="confirm_submit_no"):
                            st.session_state["confirm_submit"] = False
                            st.rerun()

                # 2. Top Question Stepper Strip (10 Columns)
                st.caption("**Question Stepper** · ● Current · ✓ Answered · Number = Unanswered")
                ROW_SIZE = 10
                for row_start in range(0, total_questions, ROW_SIZE):
                    row_end = min(row_start + ROW_SIZE, total_questions)
                    cols = st.columns(ROW_SIZE)
                    for offset in range(row_end - row_start):
                        n = row_start + offset
                        if n == idx:
                            label, kind = f"●{n + 1}", "primary"
                        elif n in attempt["answers"] and str(attempt["answers"].get(n, "")).strip():
                            label, kind = f"✓{n + 1}", "secondary"
                        else:
                            label, kind = f"{n + 1}", "secondary"
                        with cols[offset]:
                            if st.button(
                                label,
                                key=f"jump_{sess['code']}_{n}",
                                use_container_width=True,
                                type=kind,
                            ):
                                attempt["index"] = n
                                st.rerun()

                # Red-flag leave detection: auto-submit after 30s away from the tab/app
                with st.expander("System integrity monitor", expanded=False):
                    st.caption(
                        "This panel is used by the exam integrity system. "
                        "Leaving the exam tab for 30 seconds triggers automatic submission."
                    )
                    if st.button(
                        "🚩 Auto-submit (leave detection)",
                        key="leave_auto_submit_btn",
                        help="Internal: triggered when candidate leaves the app for 30s",
                    ):
                        attempt["finished"] = True
                        attempt["auto_submitted"] = True
                        attempt["left_app"] = True
                        st.rerun()

                leave_watchdog_html = """
                <!DOCTYPE html>
                <html>
                <head><meta charset="utf-8"></head>
                <body style="margin:0;padding:0;overflow:hidden;height:0;">
                <script>
                (function() {
                  var AWAY_LIMIT_MS = 30000;  // 30 seconds
                  var awayTimer = null;
                  var hasTriggered = false;

                  function forceSubmit() {
                    if (hasTriggered) return;
                    hasTriggered = true;
                    try {
                      var buttons = window.parent.document.querySelectorAll("button");
                      for (var i = 0; i < buttons.length; i++) {
                        var txt = (buttons[i].innerText || buttons[i].textContent || "").trim();
                        if (txt.indexOf("Auto-submit (leave detection)") !== -1 ||
                            txt.indexOf("🚩") !== -1) {
                          buttons[i].click();
                          return;
                        }
                      }
                      for (var i = 0; i < buttons.length; i++) {
                        var txt = (buttons[i].innerText || buttons[i].textContent || "").trim();
                        if (txt.indexOf("Yes, submit") !== -1 ||
                            txt.indexOf("Finish exam") !== -1 ||
                            txt.indexOf("Submit exam") !== -1) {
                          buttons[i].click();
                          return;
                        }
                      }
                      window.parent.location.reload();
                    } catch (e) {
                      try { window.parent.location.reload(); } catch (e2) {}
                    }
                  }

                  function startAwayTimer() {
                    if (awayTimer || hasTriggered) return;
                    awayTimer = setTimeout(function() {
                      forceSubmit();
                    }, AWAY_LIMIT_MS);
                  }

                  function cancelAwayTimer() {
                    if (awayTimer) {
                      clearTimeout(awayTimer);
                      awayTimer = null;
                    }
                  }

                  function onVisibilityChange() {
                    if (document.hidden || document.visibilityState === "hidden") {
                      startAwayTimer();
                    } else {
                      cancelAwayTimer();
                    }
                  }

                  document.addEventListener("visibilitychange", onVisibilityChange);
                  window.addEventListener("pagehide", startAwayTimer);
                  window.addEventListener("blur", function() {
                    if (document.hidden || document.visibilityState === "hidden") {
                      startAwayTimer();
                    }
                  });
                  window.addEventListener("focus", cancelAwayTimer);

                  if (document.hidden || document.visibilityState === "hidden") {
                    startAwayTimer();
                  }
                })();
                </script>
                </body>
                </html>
                """
                components.html(leave_watchdog_html, height=0)

                # 3. Question Stage Card
                qtype_label = "Objective (MCQ)" if is_mcq(q) else "Theory Response"
                st.markdown(
                    f"""
                    <div class="q-stage-card">
                        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                            <span class="q-badge">Question {idx + 1} of {total_questions}</span>
                            <span style="font-size:18px; font-weight:700; color:#0d9488;">{qtype_label}</span>
                        </div>
                        <div class="cbt-question">{q["question"]}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                show_question_image(q)

                if is_mcq(q):
                    answer_key = f"ans_mcq_{sess['code']}_{q_index}"
                    options = ["A", "B", "C", "D"]
                    opts_map = q.get("options") or {}
                    if answer_key not in st.session_state:
                        saved = attempt["answers"].get(q_index)
                        st.session_state[answer_key] = saved if saved in options else None
                    selected = st.radio(
                        "Select the correct option:",
                        options,
                        format_func=lambda letter: f"{letter}.  {opts_map.get(letter, '')}",
                        key=answer_key,
                    )
                    if selected in options:
                        attempt["answers"][q_index] = selected
                else:
                    theory_key = f"ans_th_{sess['code']}_{q_index}"
                    if theory_key not in st.session_state:
                        st.session_state[theory_key] = str(
                            attempt["answers"].get(q_index, "") or ""
                        )
                    text = st.text_area(
                        "Type your response:",
                        key=theory_key,
                        height=220,
                        placeholder="Write a clear and detailed response here...",
                    )
                    if text is not None:
                        attempt["answers"][q_index] = text

                # 4. 3-Column Bottom Navigation Action Bar
                st.divider()
                left_btn, mid_info, right_btn = st.columns([1.2, 1, 1.2])
                with left_btn:
                    if st.button(
                        "← Previous",
                        disabled=(idx == 0),
                        use_container_width=True,
                        key=f"prev_{q_index}",
                    ):
                        attempt["index"] -= 1
                        st.rerun()
                with mid_info:
                    st.markdown(
                        f"<div style='text-align:center; padding-top:0.55rem; color:#475569; font-weight:600;'>"
                        f"Item {idx + 1} / {total_questions}</div>",
                        unsafe_allow_html=True,
                    )
                with right_btn:
                    if idx < total_questions - 1:
                        if st.button("Next →", type="primary", use_container_width=True, key=f"next_{q_index}"):
                            attempt["index"] += 1
                            st.rerun()
                    else:
                        if st.button("Finish exam", type="primary", use_container_width=True, key="finish_btn"):
                            attempt["finished"] = True
                            st.rerun()

            # ---- Completed Results View ----
            else:
                mcq_indices = [i for i, q in enumerate(questions) if is_mcq(q)]
                theory_indices = [i for i, q in enumerate(questions) if not is_mcq(q)]
                score = sum(
                    1
                    for i in mcq_indices
                    if attempt["answers"].get(i) == questions[i].get("answer")
                )
                total_mcq = len(mcq_indices)
                percent = (score / total_mcq * 100) if total_mcq else 0.0
                grade = assign_grade(percent, settings["grade_boundaries"]) if total_mcq else "—"
                exam_date = datetime.now().strftime("%Y-%m-%d %H:%M")
                name_display = attempt.get("student_name") or sess["name"]
                class_display = attempt.get("student_class") or sess.get("class") or "—"

                if attempt.get("auto_submitted"):
                    if attempt.get("left_app"):
                        st.error(
                            "🚩 RED FLAG — Examination was automatically submitted because the "
                            "candidate left the application for more than 30 seconds."
                        )
                    else:
                        st.warning("Time expired — your examination was submitted automatically.")
                elif attempt.get("left_app"):
                    st.error(
                        "🚩 RED FLAG — Examination was automatically submitted because the "
                        "candidate left the application for more than 30 seconds."
                    )

                st.success("Examination completed and recorded successfully!")

                m1, m2, m3, m4 = st.columns(4)
                with m1:
                    val = f"{score} / {total_mcq}" if total_mcq else "N/A"
                    st.markdown(f'<div class="kpi-tile"><div class="kpi-label">MCQ Score</div><div class="kpi-value">{val}</div></div>', unsafe_allow_html=True)
                with m2:
                    val = f"{percent:.1f}%" if total_mcq else "—"
                    st.markdown(f'<div class="kpi-tile"><div class="kpi-label">Percentage</div><div class="kpi-value">{val}</div></div>', unsafe_allow_html=True)
                with m3:
                    st.markdown(f'<div class="kpi-tile"><div class="kpi-label">Grade</div><div class="kpi-value">{grade}</div></div>', unsafe_allow_html=True)
                with m4:
                    st.markdown(f'<div class="kpi-tile"><div class="kpi-label">Theory Items</div><div class="kpi-value">{len(theory_indices)}</div></div>', unsafe_allow_html=True)

                save_key = f"saved_result_{sess['code']}"
                if not attempt.get("result_saved") and not st.session_state.get(save_key):
                    for s in students:
                        if s.get("code") == sess["code"]:
                            s["completed"] = True
                            s["completed_at"] = datetime.now(timezone.utc).isoformat()
                            s["mcq_score"] = score
                            s["mcq_total"] = total_mcq
                            s["percent"] = round(percent, 1)
                            s["grade"] = grade
                            if attempt.get("left_app"):
                                s["red_flag"] = "left_app_30s"
                            elif attempt.get("auto_submitted"):
                                s["red_flag"] = "time_expired"
                            break
                    save_students(students)
                    st.session_state.students = students

                    subs = load_submissions()
                    already = any(
                        s.get("code") == sess["code"] and s.get("exam") == chosen_exam
                        for s in subs
                    )
                    if not already:
                        sub_rec = {
                            "code": sess["code"],
                            "name": name_display,
                            "class": class_display,
                            "exam": chosen_exam,
                            "submitted_at": exam_date,
                            "answers": {str(k): v for k, v in attempt["answers"].items()},
                            "mcq_score": score,
                            "mcq_total": total_mcq,
                            "percent": round(percent, 1),
                            "grade": grade,
                        }
                        if attempt.get("left_app"):
                            sub_rec["red_flag"] = "left_app_30s"
                        elif attempt.get("auto_submitted"):
                            sub_rec["red_flag"] = "time_expired"
                        subs.append(sub_rec)
                        save_submissions(subs)
                    attempt["result_saved"] = True
                    st.session_state[save_key] = True

                st.write("")
                photo_uri = ""
                for s in students:
                    if s.get("code") == sess["code"]:
                        photo_uri = passport_data_uri(s.get("photo_path"))
                        break
                photo_html = ""
                if photo_uri:
                    photo_html = f"""
                    <div style="float:right; margin:0 0 12px 16px; text-align:center;">
                      <img src="{photo_uri}" alt="Passport"
                           style="width:120px; height:140px; object-fit:cover;
                                  border:2px solid #4f46e5; border-radius:10px;" />
                      <div style="font-size:16px; color:#475569; margin-top:4px;">Candidate</div>
                    </div>
                    """

                results_html = f"""
                <div class="results-sheet">
                  <h2>XPEDITEMEDIA CBT — Official Result Slip</h2>
                  {photo_html}
                  <table style="width:100%; border-collapse:collapse; margin-bottom:1rem;">
                    <tr><td style="padding:6px 10px;"><strong>Candidate</strong></td><td>{name_display}</td></tr>
                    <tr><td style="padding:6px 10px;"><strong>Class</strong></td><td>{class_display}</td></tr>
                    <tr><td style="padding:6px 10px;"><strong>Access Code</strong></td><td>{sess['code']}</td></tr>
                    <tr><td style="padding:6px 10px;"><strong>Examination</strong></td><td>{chosen_exam}</td></tr>
                    <tr><td style="padding:6px 10px;"><strong>Date &amp; Time</strong></td><td>{exam_date}</td></tr>
                    <tr><td style="padding:6px 10px;"><strong>MCQ Score</strong></td><td>{score} / {total_mcq}</td></tr>
                    <tr><td style="padding:6px 10px;"><strong>Percentage</strong></td><td>{percent:.1f}%</td></tr>
                    <tr><td style="padding:6px 10px;"><strong>Grade</strong></td>
                        <td><span class="grade-badge">{grade}</span></td></tr>
                  </table>
                  <div style="clear:both;"></div>
                  <p style="font-size:18px; color:#475569;">Theory responses have been saved for teacher assessment.</p>
                </div>
                """
                st.markdown(results_html, unsafe_allow_html=True)
                st.caption("Tip: Press Ctrl+P (or Cmd+P) to print or save this slip as PDF.")

                with st.expander("📋 Review Submitted Answers", expanded=False):
                    for i, q in enumerate(questions):
                        user_answer = attempt["answers"].get(i, "")
                        if is_mcq(q):
                            correct = q.get("answer")
                            ok = user_answer == correct
                            status = "✅ Correct" if ok else ("❌ Incorrect" if user_answer else "○ Not answered")
                            st.markdown(f"**{i + 1}. {q['question']}** — {status}")
                            show_question_image(q, caption=f"Q{i+1}")
                            if user_answer in (q.get("options") or {}):
                                st.write(f"Your answer: **{user_answer}**. {q['options'][user_answer]}")
                            else:
                                st.write("Your answer: *Not answered*")
                            st.write(f"Correct answer: **{correct}**. {q['options'].get(correct, '')}")
                            if q.get("explanation"):
                                st.info(f"**Reason:** {q['explanation']}")
                        else:
                            st.markdown(f"**{i + 1}. [Theory] {q['question']}**")
                            show_question_image(q, caption=f"Q{i+1}")
                            st.write("Your answer:")
                            st.write(user_answer or "*Not answered*")
                            if q.get("explanation"):
                                st.info(f"**Marking guide:** {q['explanation']}")
                        st.divider()

                st.info("Your access code has now been locked. Please sign out to clear this terminal.")
                if st.button("Sign Out & Return to Login", type="primary", key="student_logout_after_exam"):
                    st.session_state.student_session = None
                    st.session_state.exam_attempt = None
                    st.rerun()


# ===========================================================================
# VIEW 2: TEACHER STUDIO
# ===========================================================================
elif nav_choice == "🛠️ Teacher Studio":
    if not st.session_state.teacher_authenticated:
        _, gate_col, _ = st.columns([0.8, 1.8, 0.8])
        with gate_col:
            st.markdown(
                """
                <div class="ui-card ui-card-accent">
                    <div class="q-badge">Restricted Access</div>
                    <h3 style="margin-top:0.15rem;">xpediteMedia Teacher Studio</h3>
                    <p style="color:#475569; margin-bottom:0;">
                        Enter your administrator password to manage candidates, questions, and results.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            pwd = st.text_input("Password", type="password", key="teacher_pwd")
            if st.button("Sign In to Studio", type="primary", use_container_width=True, key="teacher_login_btn"):
                if check_password(pwd, settings["password_hash"]):
                    st.session_state.teacher_authenticated = True
                    st.rerun()
                else:
                    st.error("Incorrect password.")
    else:
        subs_all = load_submissions()
        total_qs_count = sum(len(qs) for qs in bank.values())

        hdr_l, hdr_r = st.columns([4.5, 1])
        with hdr_l:
            st.subheader("Administrative Control Center")
        with hdr_r:
            if st.button("Lock Studio", use_container_width=True, key="teacher_logout_btn"):
                st.session_state.teacher_authenticated = False
                st.rerun()

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(f'<div class="kpi-tile"><div class="kpi-label">Active Exams</div><div class="kpi-value">{len(bank)}</div></div>', unsafe_allow_html=True)
        with k2:
            st.markdown(f'<div class="kpi-tile"><div class="kpi-label">Total Questions</div><div class="kpi-value">{total_qs_count}</div></div>', unsafe_allow_html=True)
        with k3:
            st.markdown(f'<div class="kpi-tile"><div class="kpi-label">Issued Codes</div><div class="kpi-value">{len(students)}</div></div>', unsafe_allow_html=True)
        with k4:
            st.markdown(f'<div class="kpi-tile"><div class="kpi-label">Submissions</div><div class="kpi-value">{len(subs_all)}</div></div>', unsafe_allow_html=True)

        st.write("")

        t_students, t_builder, t_bank, t_import, t_subs, t_settings, t_guide = st.tabs(
            [
                "🎓 Students & Codes",
                "➕ Question Builder",
                "📚 Question Bank",
                "📤 Bulk Import",
                "📥 Submissions",
                "⚙️ Settings",
                "📖 Guide & CSV",
            ]
        )

        # ---- TAB 1: Students & Codes (Registry Left, Registration Right) ----
        with t_students:
            list_col, reg_col = st.columns([1.35, 1], gap="large")
            bank_exams = list(bank.keys()) if bank else []
            subject_choices = list(dict.fromkeys(bank_exams + ALL_SUBJECTS))

            with list_col:
                st.markdown("#### Issued Access Code Registry")
                if students:
                    df = pd.DataFrame(students)
                    if "photo_path" in df.columns:
                        df = df.copy()
                        df["photo"] = df["photo_path"].apply(lambda x: "Yes" if x else "")
                    show_cols = [
                        c for c in ["code", "name", "class", "exam", "started", "completed", "percent", "grade", "photo"]
                        if c in df.columns
                    ]
                    st.dataframe(df[show_cols], hide_index=True, use_container_width=True)
                    st.download_button(
                        "⬇ Export Codes (CSV)",
                        data=df.to_csv(index=False).encode("utf-8-sig"),
                        file_name="student_access_codes.csv",
                        mime="text/csv",
                        use_container_width=True,
                        key="dl_student_codes",
                    )
                    st.divider()
                    reset_code = st.text_input(
                        "Reset a code (allow student retake)",
                        placeholder="Enter 8-character code to reset",
                        key="reset_code_input",
                    )
                    if st.button("Reset Code", use_container_width=True, key="reset_code_btn"):
                        found = False
                        for s in students:
                            if s.get("code", "").upper() == (reset_code or "").strip().upper():
                                s["completed"] = False
                                s["started"] = False
                                s.pop("completed_at", None)
                                s.pop("mcq_score", None)
                                s.pop("percent", None)
                                s.pop("grade", None)
                                found = True
                                break
                        if found:
                            save_students(students)
                            st.session_state.students = students
                            st.success("Access code reset — student can now sit the exam again.")
                            st.rerun()
                        else:
                            st.error("Code not found in registry.")
                else:
                    st.info("No students registered yet. Use the registration panel to issue access codes.")

            with reg_col:
                st.markdown("#### Register Candidate & Issue Code")
                with st.form("teacher_reg_form", clear_on_submit=True):
                    t_name = st.text_input("Student full name *")
                    t_class = st.text_input("Class / Form", placeholder="e.g. SS2 Science")
                    t_photo = st.file_uploader(
                        "Passport photograph (optional)",
                        type=["png", "jpg", "jpeg", "webp"],
                        key="teacher_reg_passport",
                    )
                    t_subjects = st.multiselect(
                        "Examination subjects *",
                        options=subject_choices,
                        default=[],
                        key="teacher_reg_subjects",
                        help="Select every subject this student is taking.",
                    )
                    submitted = st.form_submit_button("Generate Access Code(s)", type="primary", use_container_width=True)
                    if submitted:
                        if not t_name.strip():
                            st.error("Enter student name.")
                        elif not t_subjects:
                            st.error("Select at least one subject.")
                        else:
                            photo_path = save_passport_photo(t_photo) if t_photo is not None else None
                            existing = {s.get("code", "").upper() for s in students}
                            created = []
                            for subj in t_subjects:
                                code = generate_access_code(existing)
                                existing.add(code.upper())
                                rec = {
                                    "code": code,
                                    "name": t_name.strip(),
                                    "class": t_class.strip(),
                                    "exam": subj,
                                    "registered_at": datetime.now(timezone.utc).isoformat(),
                                    "completed": False,
                                    "started": False,
                                }
                                if photo_path:
                                    rec["photo_path"] = photo_path
                                students.append(rec)
                                created.append((subj, code))
                            save_students(students)
                            st.session_state.students = students
                            codes_txt = ", ".join(f"{s}: **{c}**" for s, c in created)
                            st.success(f"✅ Registered **{t_name.strip()}** — {codes_txt}")
                            st.rerun()

        # ---- TAB 2: Question Builder ----
        with t_builder:
            existing_names = list(bank.keys())
            builder_type = st.radio(
                "Select Question Type to Create",
                ["➕ Objective (MCQ)", "📝 Theory Question"],
                horizontal=True,
                key="builder_type_radio",
            )
            st.divider()

            if builder_type == "➕ Objective (MCQ)":
                exam_mode = st.radio(
                    "Target examination", ["Choose existing exam", "Create new exam"],
                    horizontal=True, key="mcq_exam_mode",
                )
                if exam_mode == "Choose existing exam" and existing_names:
                    exam_name = st.selectbox("Exam", existing_names, key="mcq_existing")
                else:
                    exam_name = st.text_input("New exam name", key="mcq_new")

                new_image_file = st.file_uploader(
                    "Picture (optional)", type=["png", "jpg", "jpeg", "gif", "webp", "bmp"], key="mcq_img"
                )
                new_image_url = st.text_input("Or image URL", key="mcq_img_url")

                with st.form("mcq_form", clear_on_submit=True):
                    question_text = st.text_area("Question prompt")
                    c1, c2 = st.columns(2)
                    with c1:
                        option_a = st.text_input("Option A")
                        option_b = st.text_input("Option B")
                    with c2:
                        option_c = st.text_input("Option C")
                        option_d = st.text_input("Option D")
                    correct = st.selectbox("Correct answer", ["A", "B", "C", "D"])
                    explanation = st.text_area("Explanation (optional)")
                    if st.form_submit_button("Save MCQ Question", type="primary", use_container_width=True):
                        if not (exam_name or "").strip():
                            st.error("Enter an exam name.")
                        elif not question_text.strip() or not all(
                            [option_a.strip(), option_b.strip(), option_c.strip(), option_d.strip()]
                        ):
                            st.error("Enter question and all four options.")
                        else:
                            new_q = {
                                "type": "mcq",
                                "question": question_text.strip(),
                                "options": {
                                    "A": option_a.strip(), "B": option_b.strip(),
                                    "C": option_c.strip(), "D": option_d.strip(),
                                },
                                "answer": correct,
                                "explanation": explanation.strip(),
                            }
                            path = save_uploaded_image(new_image_file)
                            if path:
                                new_q["image_path"] = path
                            if (new_image_url or "").strip():
                                new_q["image_url"] = new_image_url.strip()
                            bank.setdefault(exam_name.strip(), []).append(new_q)
                            save_bank(bank)
                            st.success("MCQ saved.")
                            st.rerun()
            else:
                th_mode = st.radio(
                    "Target examination", ["Choose existing exam", "Create new exam"],
                    horizontal=True, key="th_exam_mode",
                )
                if th_mode == "Choose existing exam" and existing_names:
                    th_exam = st.selectbox("Exam", existing_names, key="th_existing")
                else:
                    th_exam = st.text_input("New exam name", key="th_new")

                th_image_file = st.file_uploader(
                    "Picture / diagram (optional)",
                    type=["png", "jpg", "jpeg", "gif", "webp", "bmp"],
                    key="th_img",
                )
                th_image_url = st.text_input("Or image URL", key="th_img_url")

                with st.form("theory_form", clear_on_submit=True):
                    th_q = st.text_area("Theory question", height=160)
                    th_note = st.text_area(
                        "Marking note / sample points (optional, for teachers)",
                        height=120,
                    )
                    if st.form_submit_button("Save Theory Question", type="primary", use_container_width=True):
                        if not (th_exam or "").strip():
                            st.error("Enter an exam name.")
                        elif not th_q.strip():
                            st.error("Enter the theory question.")
                        else:
                            new_q = {
                                "type": "theory",
                                "question": th_q.strip(),
                                "options": {},
                                "answer": "",
                                "explanation": th_note.strip(),
                            }
                            path = save_uploaded_image(th_image_file)
                            if path:
                                new_q["image_path"] = path
                            if (th_image_url or "").strip():
                                new_q["image_url"] = th_image_url.strip()
                            bank.setdefault(th_exam.strip(), []).append(new_q)
                            save_bank(bank)
                            st.success("Theory question saved.")
                            st.rerun()

        # ---- TAB 3: Question Bank ----
        with t_bank:
            if not bank:
                st.info("Question bank is empty.")
            else:
                f_col1, f_col2, f_col3 = st.columns([1.2, 1.5, 1])
                with f_col1:
                    filter_exam = st.selectbox(
                        "Filter by exam", ["All exams"] + list(bank.keys()), key="mgmt_filter"
                    )
                with f_col2:
                    search_q = st.text_input("Search question text", key="mgmt_search", placeholder="Type keyword...")
                with f_col3:
                    st.write("")
                    st.write("")
                    export_df = questions_to_dataframe(bank)
                    st.download_button(
                        "⬇ Export Bank (CSV)",
                        data=export_df.to_csv(index=False).encode("utf-8-sig"),
                        file_name="question_bank_export.csv",
                        mime="text/csv",
                        use_container_width=True,
                        key="dl_question_bank",
                    )

                filtered_bank = {}
                flat = []
                for ename, qs in bank.items():
                    if filter_exam != "All exams" and ename != filter_exam:
                        continue
                    matching_qs = []
                    for i, q in enumerate(qs):
                        if search_q and search_q.lower() not in q.get("question", "").lower():
                            continue
                        flat.append((ename, i, q))
                        matching_qs.append(q)
                    if matching_qs:
                        filtered_bank[ename] = matching_qs

                st.caption(f"Showing {len(flat)} question(s)")
                bank_view = st.radio(
                    "Display Mode",
                    ["📋 Table View", "🔍 Inspect & Delete", "📊 Summary"],
                    horizontal=True,
                    key="bank_view_mode",
                )

                if bank_view == "📋 Table View":
                    list_df = questions_to_dataframe(filtered_bank)
                    st.dataframe(list_df, hide_index=True, use_container_width=True)
                elif bank_view == "🔍 Inspect & Delete":
                    for ename, q_idx, q in flat:
                        q_header = q.get("question") or f"Question {q_idx + 1}"
                        with st.expander(q_header):
                            st.write(f"**Exam:** {ename} · **Type:** {'MCQ' if is_mcq(q) else 'Theory'}")
                            st.markdown(f"**Question:** {q.get('question', '')}")
                            show_question_image(q)
                            if is_mcq(q):
                                opts = q.get("options") or {}
                                st.write(
                                    f"**A.** {opts.get('A','')}  \n"
                                    f"**B.** {opts.get('B','')}  \n"
                                    f"**C.** {opts.get('C','')}  \n"
                                    f"**D.** {opts.get('D','')}"
                                )
                                st.write(f"**Correct Answer:** {q.get('answer')}")
                            else:
                                st.caption("Theory question — students submit written answers.")
                            if q.get("explanation"):
                                st.caption(f"Marking guide: {q['explanation']}")
                            if st.button("🗑 Delete question", key=f"del_{ename}_{q_idx}"):
                                bank[ename].pop(q_idx)
                                if not bank[ename]:
                                    del bank[ename]
                                save_bank(bank)
                                st.success("Question deleted.")
                                st.rerun()
                else:
                    summary = pd.DataFrame(
                        [{"Exam": n, "Questions": len(qs)} for n, qs in bank.items()]
                    )
                    st.dataframe(summary, hide_index=True, use_container_width=True)

        # ---- TAB 4: Bulk Import ----
        with t_import:
            st.markdown("#### Bulk Import Questions from CSV or Excel")
            st.markdown(
                "Required columns: `exam`, `question`. For MCQ also include: `option_a`…`option_d`, `correct_answer`. "
                "Optional: `type` (`mcq` or `theory`), `explanation`, `image_url`."
            )
            uploaded = st.file_uploader("Upload CSV or Excel file", type=["csv", "xlsx", "xls"], key="import_file")
            import_mode = st.radio(
                "Import behaviour",
                ["Add questions to existing bank", "Replace questions for exams in the file"],
                horizontal=True,
                key="import_mode",
            )
            if uploaded is not None:
                try:
                    if uploaded.name.lower().endswith(".csv"):
                        frame = pd.read_csv(uploaded, dtype=str).fillna("")
                    else:
                        frame = pd.read_excel(uploaded, dtype=str).fillna("")

                    clean_cols = {}
                    for col in frame.columns:
                        c_norm = str(col).strip().lower()
                        if c_norm in {"subject", "exam_name", "examination"}:
                            clean_cols[col] = "exam"
                        elif c_norm in {"questions", "question_text", "q"}:
                            clean_cols[col] = "question"
                        elif c_norm in {"opt_a", "option a", "a"}:
                            clean_cols[col] = "option_a"
                        elif c_norm in {"opt_b", "option b", "b"}:
                            clean_cols[col] = "option_b"
                        elif c_norm in {"opt_c", "option c", "c"}:
                            clean_cols[col] = "option_c"
                        elif c_norm in {"opt_d", "option d", "d"}:
                            clean_cols[col] = "option_d"
                        elif c_norm in {"ans", "answer", "correct"}:
                            clean_cols[col] = "correct_answer"
                        else:
                            clean_cols[col] = c_norm
                    frame = frame.rename(columns=clean_cols)

                    if "exam" not in frame.columns or "question" not in frame.columns:
                        st.error("Missing required columns: exam, question")
                    else:
                        st.dataframe(frame.head(8), use_container_width=True)
                        if st.button("Import Questions Now", type="primary", key="import_questions_btn"):
                            imported = {}
                            errors = []
                            for row_number, (_, row) in enumerate(frame.iterrows(), start=2):
                                exam = str(row.get("exam", "")).strip()
                                if not exam:
                                    errors.append(f"Row {row_number}: blank exam.")
                                    continue
                                try:
                                    q = row_to_question(row)
                                    imported.setdefault(exam, []).append(q)
                                except ValueError as exc:
                                    errors.append(f"Row {row_number}: {exc}")
                            if errors:
                                st.error("Import problems:")
                                for e in errors[:20]:
                                    st.write(f"- {e}")
                            elif not imported:
                                st.error("No valid questions found.")
                            else:
                                for exam, qs in imported.items():
                                    if import_mode.startswith("Replace"):
                                        bank[exam] = qs
                                    else:
                                        bank.setdefault(exam, []).extend(qs)
                                save_bank(bank)
                                total_q = sum(map(len, imported.values()))
                                exam_list = ", ".join(imported.keys())
                                st.success(
                                    f"✅ **Import successful!** Imported **{total_q}** question(s) "
                                    f"across **{len(imported)}** exam(s): {exam_list}."
                                )
                                st.balloons()
                                st.rerun()
                except Exception as exc:
                    st.error(f"Could not read file: {exc}")

        # ---- TAB 5: Submissions ----
        with t_subs:
            subs = subs_all
            if not subs:
                st.info("No submissions recorded yet.")
            else:
                results_df = pd.DataFrame([
                    {
                        "Student": sub.get("name", ""),
                        "Class": sub.get("class", ""),
                        "Access Code": sub.get("code", ""),
                        "Examination": sub.get("exam", ""),
                        "Date Submitted": sub.get("submitted_at", ""),
                        "MCQ Score": f"{sub.get('mcq_score', 0)}/{sub.get('mcq_total', 0)}",
                        "Percentage": sub.get("percent", 0),
                        "Grade": sub.get("grade", ""),
                        "Red Flag": (
                            "🚩 Left app (30s)" if sub.get("red_flag") == "left_app_30s"
                            else ("⏱ Time expired" if sub.get("red_flag") == "time_expired" else "")
                        ),
                    }
                    for sub in subs
                ])
                s_hdr_l, s_hdr_r = st.columns([2.5, 1])
                with s_hdr_l:
                    st.markdown("#### Recorded Results")
                with s_hdr_r:
                    st.download_button(
                        "⬇ Download Results",
                        data=results_df.to_csv(index=False).encode("utf-8-sig"),
                        file_name="xpeditemedia_exam_results.csv",
                        mime="text/csv",
                        use_container_width=True,
                        key="dl_exam_results",
                    )

                st.dataframe(results_df.iloc[::-1], hide_index=True, use_container_width=True)
                st.divider()
                st.markdown("#### Theory Scripts Review")
                for sub in reversed(subs[-50:]):
                    flag_note = ""
                    if sub.get("red_flag") == "left_app_30s":
                        flag_note = " · 🚩 LEFT APP"
                    elif sub.get("red_flag") == "time_expired":
                        flag_note = " · ⏱ TIME EXPIRED"
                    with st.expander(
                        f"{sub.get('name')} ({sub.get('code')}) · {sub.get('exam')} · "
                        f"MCQ {sub.get('mcq_score')}/{sub.get('mcq_total')} ({sub.get('percent')}%) · Grade {sub.get('grade')}{flag_note}"
                    ):
                        st.caption(f"Submitted at: {sub.get('submitted_at')}")
                        if sub.get("red_flag") == "left_app_30s":
                            st.error("🚩 Red flag: Candidate left the application for more than 30 seconds.")
                        elif sub.get("red_flag") == "time_expired":
                            st.warning("⏱ Auto-submitted: Examination time expired.")
                        answers = sub.get("answers") or {}
                        exam_qs = bank.get(sub.get("exam"), [])
                        found_theory = False
                        for i_str, ans in answers.items():
                            try:
                                i = int(i_str)
                            except ValueError:
                                continue
                            if i < len(exam_qs) and not is_mcq(exam_qs[i]):
                                found_theory = True
                                st.markdown(f"**Theory Q{i + 1}:** {exam_qs[i]['question']}")
                                st.write(ans or "*[No answer submitted]*")
                                st.divider()
                        if not found_theory:
                            st.caption("No theory questions in this submission.")

        # ---- TAB 6: Settings ----
        with t_settings:
            st.markdown("#### Administrator Password")
            p_col1, p_col2 = st.columns(2)
            with p_col1:
                new_pwd = st.text_input("New password", type="password", key="new_pwd")
            with p_col2:
                new_pwd2 = st.text_input("Confirm new password", type="password", key="new_pwd2")
            if st.button("Update Password", key="update_pwd_btn"):
                if not new_pwd:
                    st.error("Password cannot be empty.")
                elif new_pwd != new_pwd2:
                    st.error("Passwords do not match.")
                else:
                    settings["password_hash"] = hash_password(new_pwd)
                    save_settings(settings)
                    st.session_state.settings = settings
                    st.success("Password updated.")

            st.divider()
            st.markdown("#### Default Examination Duration")
            dur_col1, dur_col2 = st.columns([2.5, 1])
            with dur_col1:
                default_dur = st.number_input(
                    "Default duration (minutes, 0 = untimed)",
                    min_value=0, max_value=300,
                    value=int(settings.get("default_duration_minutes", 30)),
                    key="default_duration_input",
                )
            with dur_col2:
                st.write("")
                st.write("")
                if st.button("Save Default", use_container_width=True, key="save_default_dur_btn"):
                    settings["default_duration_minutes"] = int(default_dur)
                    save_settings(settings)
                    st.session_state.settings = settings
                    st.success("Saved.")

            st.divider()
            st.markdown("#### Grade Boundaries (%)")
            gb = settings.get("grade_boundaries", DEFAULT_SETTINGS["grade_boundaries"])
            gcols = st.columns(6)
            new_gb = {}
            for i, letter in enumerate(["A", "B", "C", "D", "E", "F"]):
                with gcols[i]:
                    new_gb[letter] = st.number_input(
                        letter, min_value=0, max_value=100,
                        value=int(gb.get(letter, 0)), key=f"gb_{letter}",
                    )
            if st.button("Save Grade Boundaries", key="save_grades_btn"):
                settings["grade_boundaries"] = new_gb
                save_settings(settings)
                st.session_state.settings = settings
                st.success("Saved.")

            st.divider()
            st.markdown("#### Per-Examination Duration Overrides")
            if not bank:
                st.caption("No examinations in the bank yet.")
            for exam_name in list(bank.keys()):
                current = int(
                    settings.get("exam_durations", {}).get(
                        exam_name, settings.get("default_duration_minutes", 30)
                    )
                )
                d_col1, d_col2 = st.columns([2.5, 1])
                with d_col1:
                    val = st.number_input(
                        f"«{exam_name}» (min)",
                        min_value=0, max_value=300, value=current, key=f"dur_{exam_name}",
                    )
                with d_col2:
                    st.write("")
                    st.write("")
                    if st.button("Save", key=f"save_dur_{exam_name}", use_container_width=True):
                        settings.setdefault("exam_durations", {})[exam_name] = int(val)
                        save_settings(settings)
                        st.session_state.settings = settings
                        st.success("Saved.")

        # ---- TAB 7: Guide & CSV Template ----
        with t_guide:
            g_col1, g_col2 = st.columns([1.3, 1], gap="large")

            with g_col1:
                st.markdown("#### Question Import CSV / Excel Format")
                template = pd.DataFrame(
                    [
                        {
                            "exam": "Sample Exam",
                            "type": "mcq",
                            "question": "Which part is the brain of the computer?",
                            "option_a": "Monitor",
                            "option_b": "CPU",
                            "option_c": "Keyboard",
                            "option_d": "Mouse",
                            "correct_answer": "B",
                            "explanation": "CPU processes instructions.",
                            "image_url": "",
                        },
                        {
                            "exam": "Sample Exam",
                            "type": "theory",
                            "question": "Explain two differences between hardware and software.",
                            "option_a": "",
                            "option_b": "",
                            "option_c": "",
                            "option_d": "",
                            "correct_answer": "",
                            "explanation": "Hardware physical; software programs.",
                            "image_url": "",
                        },
                    ]
                )
                st.dataframe(template, hide_index=True, use_container_width=True)
                st.download_button(
                    "⬇ Download CSV Template",
                    data=template.to_csv(index=False).encode("utf-8-sig"),
                    file_name="exam_question_template.csv",
                    mime="text/csv",
                    type="primary",
                    key="dl_csv_template",
                )
                st.markdown(
                    """
                    **Required columns:** `exam`, `question`  
                    **For MCQ also include:** `option_a`, `option_b`, `option_c`, `option_d`, `correct_answer`  
                    **Optional:** `type` (`mcq` or `theory`), `explanation`, `image_url`
                    """
                )

            with g_col2:
                st.markdown(
                    """
                    <div class="ui-card ui-card-accent">
                        <h4 style="margin-top:0;">Workflow Overview</h4>
                        <ol style="color:#334155; line-height:1.65; padding-left:1.3rem;">
                            <li>Select <strong>🛠️ Teacher Studio</strong> from the top navigation bar and sign in.</li>
                            <li>Under <strong>Students &amp; Codes</strong>, register each candidate and select their subjects to generate unique 8-character codes.</li>
                            <li>Distribute the generated codes to the students.</li>
                            <li>Candidates sign in via <strong>🎓 Student Exam Portal</strong> using their code.</li>
                            <li>Once submitted or timed out, codes lock automatically and scores appear under <strong>Submissions</strong>.</li>
                        </ol>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown(
                    """
                    <div class="ui-card ui-card-teal" style="margin-top:1rem;">
                        <h4 style="margin-top:0;">🔒 Exam Integrity (Red Flag)</h4>
                        <p style="color:#334155; line-height:1.5;">
                            While a student is writing an exam, if they leave the browser tab or switch away
                            from the application for <strong>30 consecutive seconds</strong>, the system will
                            automatically submit their examination as a red-flag event.
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )