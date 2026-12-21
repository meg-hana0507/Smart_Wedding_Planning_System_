
import base64
from pathlib import Path

import streamlit as st


# =========================================================
# PROJECT PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parents[2]

BACKGROUND_IMAGE = (
    BASE_DIR / "assets" / "wedding_background.jpeg"
)


# =========================================================
# APPLY WEDDING THEME
# =========================================================

def apply_wedding_theme():

    if not BACKGROUND_IMAGE.exists():

        st.error(
            f"Wedding background image not found: {BACKGROUND_IMAGE}"
        )

        return

    # Read background image
    with open(BACKGROUND_IMAGE, "rb") as image_file:

        encoded_image = base64.b64encode(
            image_file.read()
        ).decode("utf-8")

    # -----------------------------------------------------
    # CUSTOM CSS
    # -----------------------------------------------------

    css = f"""
    <style>

    /* =================================================
       MAIN APPLICATION BACKGROUND
    ================================================= */

    .stApp {{

        background-image:
            linear-gradient(
                rgba(35, 25, 20, 0.48),
                rgba(35, 25, 20, 0.58)
            ),
            url("data:image/jpeg;base64,{encoded_image}");

        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}


    /* =================================================
       SIDEBAR
    ================================================= */

    [data-testid="stSidebar"] {{

        background: rgba(48, 35, 30, 0.97);

        border-right:
            1px solid rgba(198, 164, 106, 0.55);
    }}

    [data-testid="stSidebar"] > div:first-child {{

        background: transparent;
    }}


    /* SIDEBAR HEADINGS */

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {{

        color: #f5dfba !important;

        font-family: Georgia, serif;
    }}


    /* SIDEBAR TEXT */

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span {{

        color: #fff8ec;
    }}


    /* =================================================
       SIDEBAR NAVIGATION BUTTONS
    ================================================= */

    [data-testid="stSidebar"] .stButton button {{

        width: 100%;

        min-height: 45px;

        text-align: left;

        background: transparent;

        color: #fff8ec;

        border: 1px solid transparent;

        border-radius: 9px;

        padding: 8px 12px;

        font-size: 14px;

        font-weight: 500;

        transition: all 0.2s ease;
    }}


    /* HOVER EFFECT */

    [data-testid="stSidebar"] .stButton button:hover {{

        background: rgba(198, 164, 106, 0.18);

        border-color: #b79560;

        color: #f5dfba;
    }}


    /* ACTIVE BUTTON */

    [data-testid="stSidebar"] .stButton button[kind="primary"] {{

        background: #795b42;

        color: #fff8ec;

        border: 1px solid #c6a46a;
    }}


    /* =================================================
       SIDEBAR DIVIDERS
    ================================================= */

    [data-testid="stSidebar"] hr {{

        border-color: rgba(198, 164, 106, 0.35);

        margin-top: 18px;

        margin-bottom: 18px;
    }}


    /* =================================================
       MAIN CONTENT
    ================================================= */

    .main .block-container {{

        padding-top: 2rem;

        padding-bottom: 3rem;

        max-width: 1450px;
    }}


    /* MAIN HEADINGS */

    .stApp h1,
    .stApp h2,
    .stApp h3 {{

        color: #fff8ec;
    }}


    /* =================================================
       BUTTONS
    ================================================= */

    .stButton > button {{

        background-color: #b79560;

        color: white;

        border: none;

        border-radius: 9px;

        font-weight: 600;

        transition: all 0.2s ease;
    }}


    .stButton > button:hover {{

        background-color: #8f7048;

        color: white;
    }}


    /* =================================================
       INPUT FIELDS
    ================================================= */

    .stTextInput input,
    .stNumberInput input,
    .stDateInput input {{

        background-color: #fffaf2;

        color: #49372e;

        border-radius: 8px;
    }}


    /* =================================================
       METRIC CARDS
    ================================================= */

    [data-testid="stMetric"] {{

        background: rgba(255, 250, 242, 0.96);

        padding: 15px;

        border-radius: 13px;

        border: 1px solid #d8c19e;
    }}


    [data-testid="stMetric"] label,
    [data-testid="stMetricValue"] {{

        color: #49372e !important;
    }}


    /* =================================================
       RESPONSIVE DESIGN
    ================================================= */

    @media (max-width: 768px) {{

        .main .block-container {{

            padding-left: 1rem;

            padding-right: 1rem;
        }}

    }}

    </style>
    """

    st.markdown(
        css,
        unsafe_allow_html=True
    )
