"""
Mars Mission Simulator & Space Explorer AI
Tagline: "Your Mission. Your Decisions. Your Journey to Mars & Beyond."

An educational, beginner-friendly Streamlit web application powered by Groq AI,
Plotly, Requests, and Pillow. Supports both English and Hinglish (Roman Urdu),
Mars mission planning, and a Solar System, Stars & Sky Visual Explorer.
"""

import io
import os
from datetime import datetime
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st
from dotenv import load_dotenv
from groq import Groq, APIError, APIConnectionError, RateLimitError
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# 1. CONFIGURATION & CONSTANTS
# ---------------------------------------------------------------------------
load_dotenv()

APP_TITLE = "Mars Mission Simulator & Space Explorer AI"
APP_TAGLINE = "Your Mission. Your Decisions. Your Journey to Mars & Beyond."
DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"
IMAGE_REQUEST_TIMEOUT = 6

NAV_SECTIONS = [
    "Home Dashboard",
    "Solar System, Stars & Sky",
    "Create Mission",
    "Mission Objectives",
    "Budget Manager",
    "Mars Environment",
    "Equipment Selection",
    "AI Mission Advisor",
    "Mission Simulator",
    "Mission Report",
]

MISSION_TYPES = [
    "Rover Exploration",
    "Orbiter Mission",
    "Robotic Lander",
    "Scientific Research Mission",
    "Future Human Exploration Study",
]

DURATION_OPTIONS = [
    "30 days",
    "90 days",
    "180 days",
    "1 year",
    "Custom duration",
]

MARS_REGIONS = [
    "Jezero Crater (Ancient Lakebed & Delta)",
    "Gale Crater (Layered Sedimentary Mound)",
    "Arcadia Planitia (Smooth Northern Plains)",
    "Valles Marineris (Vast Canyon System)",
    "Olympus Mons Flanks (Volcanic Shield Region)",
    "Hellas Planitia (Deep Impact Basin)",
    "North Polar Layered Deposits (Water-Ice Cap)",
]

BUDGET_CATEGORIES = [
    "Spacecraft development",
    "Scientific instruments",
    "Landing systems",
    "Power systems",
    "Communication systems",
    "Navigation systems",
    "Mission operations",
    "Contingency reserve",
]

IMAGE_SOURCES: dict[str, dict[str, str]] = {
    "mars_hero": {
        "url": "https://upload.wikimedia.org/wikipedia/commons/7/7e/Context_mapmerbsol2239.jpg",
        "title": "MARS RECONNAISSANCE & SURFACE",
        "subtitle": "Educational Planetary Context View",
        "accent": "#E05A47",
    },
    "mars_surface": {
        "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/85/Descent_of_Phoenix_with_a_crater_in_the_background_taken_by_Mars_Reconnaissance_Orbiter.jpg/1280px-Descent_of_Phoenix_with_a_crater_in_the_background_taken_by_Mars_Reconnaissance_Orbiter.jpg",
        "title": "MARTIAN SURFACE & CRATER",
        "subtitle": "Descent & Terrain Observation",
        "accent": "#D96B43",
    },
    "mars_rover": {
        "url": "https://upload.wikimedia.org/wikipedia/commons/7/7e/Context_mapmerbsol2239.jpg",
        "title": "SURFACE ROVER OPERATIONS",
        "subtitle": "Mobility & Traverse Planning",
        "accent": "#E87A5D",
    },
    "mars_spacecraft": {
        "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/85/Descent_of_Phoenix_with_a_crater_in_the_background_taken_by_Mars_Reconnaissance_Orbiter.jpg/1280px-Descent_of_Phoenix_with_a_crater_in_the_background_taken_by_Mars_Reconnaissance_Orbiter.jpg",
        "title": "ENTRY, DESCENT & LANDING",
        "subtitle": "Spacecraft & Orbital Systems",
        "accent": "#4EA8DE",
    },
    "dust_storm": {
        "url": "https://upload.wikimedia.org/wikipedia/commons/7/7e/Context_mapmerbsol2239.jpg",
        "title": "ATMOSPHERIC DUST DYNAMICS",
        "subtitle": "Seasonal Dust & Solar Impact",
        "accent": "#C86432",
    },
    "instruments": {
        "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/85/Descent_of_Phoenix_with_a_crater_in_the_background_taken_by_Mars_Reconnaissance_Orbiter.jpg/1280px-Descent_of_Phoenix_with_a_crater_in_the_background_taken_by_Mars_Reconnaissance_Orbiter.jpg",
        "title": "SCIENCE PAYLOAD & SENSORS",
        "subtitle": "Spectrometry, Imaging & Radar",
        "accent": "#56CFE1",
    },
}

# Catalog for Solar System, Stars & Sky Explorer
SPACE_OBJECTS_CATALOG: dict[str, dict[str, Any]] = {
    "Moon (Chand / Earth's Satellite)": {
        "visual_type": "moon",
        "color_desc": "Silvery-Grey & Charcoal Craters",
        "size_desc": "Diameter: ~3,474 km (About 1/4th the width of Earth)",
        "temp_desc": "+120 °C (Day) to -130 °C (Night)",
        "summary_en": "Earth's only natural satellite, covered in impact craters, dark volcanic plains (maria), and water ice in permanently shadowed polar craters.",
        "summary_hi": "Moon (Chand) Earth ka wahid natural satellite hai. Is ki satah (surface) par bohat zyada craters aur grey dust hai, aur poles par water ice bhi milti hai.",
    },
    "Jupiter (Gas Giant Planet)": {
        "visual_type": "jupiter",
        "color_desc": "Cream, Orange, Brown & Rust Bands + Great Red Spot",
        "size_desc": "Diameter: ~139,820 km (11x wider than Earth — largest planet in Solar System)",
        "temp_desc": "Cloud tops around -110 °C",
        "summary_en": "A massive gas giant made mostly of hydrogen and helium, famous for colorful cloud bands, the giant Great Red Spot storm, and over 90 moons.",
        "summary_hi": "Jupiter hamare Solar System ka sabse bada planet hai. Ye gas (hydrogen aur helium) se bana hai aur is par orange-white pattiyan aur aik bohot bada toofan 'Great Red Spot' hai.",
    },
    "Sun (Hamara Suraj - Yellow Dwarf Star)": {
        "visual_type": "sun",
        "color_desc": "Brilliant White-Yellow (Appears Yellow/Orange from Earth)",
        "size_desc": "Diameter: ~1.39 million km (109x wider than Earth)",
        "temp_desc": "Surface: ~5,500 °C | Core: ~15 million °C",
        "summary_en": "A G-type main-sequence star at the center of our Solar System whose nuclear fusion provides heat and light for life on Earth.",
        "summary_hi": "Sun (Suraj) aik medium size ka star hai jo Solar System ke beech mein hai. Is ke andar nuclear fusion se roshni aur garmi paida hoti hai.",
    },
    "Stars: Colors, Sizes & Types (Sitaray)": {
        "visual_type": "stars_comparison",
        "color_desc": "Blue (Hottest) → White → Yellow → Orange → Red (Coolest)",
        "size_desc": "From small Red Dwarfs (~0.1x Sun) to Red Supergiants (1,000x+ Sun)",
        "temp_desc": "~3,000 °C (Red Stars) up to >30,000 °C (Blue Stars)",
        "summary_en": "Stars come in many sizes and colors depending on their surface temperature and mass. Hot massive stars shine blue-white, while cooler stars glow orange or red.",
        "summary_hi": "Sitaron (Stars) ka rang aur size unke temperature par depend karta hai: sabse garam sitaray Blue/White hotay hain, medium Yellow (jaise Suraj), aur thanday sitaray Red/Orange dikhte hain.",
    },
    "Night Sky, Constellations & Milky Way": {
        "visual_type": "night_sky",
        "color_desc": "Deep Indigo-Black Sky with Multi-Colored Stars & Milky Way Band",
        "size_desc": "Milky Way Galaxy is ~100,000 light-years across with 100+ billion stars",
        "temp_desc": "Deep space background ~ -270 °C (2.7 K)",
        "summary_en": "When you look up at a dark night sky, you see stars at different distances, star patterns (constellations), planets, and the glowing band of our Milky Way galaxy.",
        "summary_hi": "Raat ke aasman (Night Sky) mein jo chamaktay sitaray aur doodhiya patti (Milky Way) dikhti hai, wo hamari apni galaxy ke arabon sitaray aur planets hain.",
    },
}

OBJECTIVES_CATALOG: list[dict[str, Any]] = [
    {
        "id": "geology",
        "title": "Study Martian geology",
        "icon": "🪨",
        "image_key": "mars_surface",
        "cost_mc": 120,
        "summary": "Examine rock layers, craters, volcanoes, and canyons to reconstruct Mars's geological history.",
        "importance": "Helps scientists understand how planetary crusts form, erode, and evolve over billions of years.",
    },
    {
        "id": "water_ice",
        "title": "Investigate water ice",
        "icon": "🧊",
        "image_key": "mars_spacecraft",
        "cost_mc": 150,
        "summary": "Map subsurface ice deposits, polar caps, and hydrated minerals across the Martian crust.",
        "importance": "Water ice is vital for astrobiology and could serve as a future resource (ISRU) for human missions.",
    },
    {
        "id": "biosignatures",
        "title": "Search for signs of ancient microbial life",
        "icon": "🔬",
        "image_key": "instruments",
        "cost_mc": 180,
        "summary": "Analyze ancient lakebeds, deltas, and clay/sulfate minerals for organic molecules or textures.",
        "importance": "Addresses a central question in planetary science: did habitable conditions once support microbial life on Mars?",
    },
    {
        "id": "atmosphere",
        "title": "Analyze the Martian atmosphere",
        "icon": "🌬️",
        "image_key": "mars_spacecraft",
        "cost_mc": 95,
        "summary": "Measure carbon dioxide, nitrogen, argon, trace gases, pressure cycles, and atmospheric escape.",
        "importance": "Explains how Mars lost much of its early atmosphere and shifted from a wetter past to a cold, thin present.",
    },
    {
        "id": "dust_storms",
        "title": "Study dust storms",
        "icon": "🌪️",
        "image_key": "dust_storm",
        "cost_mc": 85,
        "summary": "Track local, regional, and planet-encircling dust storms and how fine dust heats the atmosphere.",
        "importance": "Dust storms alter surface temperatures, reduce solar power efficiency, and affect entry/descent safety.",
    },
    {
        "id": "tech_demo",
        "title": "Test new exploration technologies",
        "icon": "⚙️",
        "image_key": "mars_rover",
        "cost_mc": 110,
        "summary": "Validate autonomous navigation, precision landing, communications, or resource-processing prototypes.",
        "importance": "Reduces risk and improves capability for future robotic and human missions to the Red Planet.",
    },
    {
        "id": "landing_sites",
        "title": "Explore potential landing regions",
        "icon": "🛰️",
        "image_key": "mars_hero",
        "cost_mc": 90,
        "summary": "Survey candidate landing zones for terrain smoothness, scientific value, and solar/thermal conditions.",
        "importance": "Balances high-value science targets against engineering safety constraints during touchdown.",
    },
]

ENVIRONMENT_TOPICS: list[dict[str, str]] = [
    {
        "topic": "Average surface temperature",
        "icon": "🌡️",
        "image_key": "mars_surface",
        "explanation": (
            "Mars has a mean surface temperature of roughly -55 °C to -63 °C (about 210–218 K). "
            "Because the atmosphere is thin and holds heat poorly, temperatures swing widely between day "
            "and night and vary strongly by latitude and season—reaching up to around +20 °C to +27 °C at "
            "midday near the equator in summer, while dropping below -120 °C near winter poles."
        ),
        "fact": "A warm summer afternoon near the Martian equator can feel mild at foot level while freezing just a meter higher or after sunset.",
    },
    {
        "topic": "Atmospheric composition",
        "icon": "🧪",
        "image_key": "mars_spacecraft",
        "explanation": (
            "Mars's thin atmosphere is composed primarily of carbon dioxide (~95% CO₂), along with "
            "molecular nitrogen (~2.6–2.7%), argon (~1.6–1.9%), and trace amounts of oxygen (~0.13–0.17%), "
            "carbon monoxide, and water vapor."
        ),
        "fact": "Humans cannot breathe Martian air directly due to its low pressure and tiny oxygen fraction, though technology can split CO₂ to produce oxygen.",
    },
    {
        "topic": "Atmospheric pressure",
        "icon": "📉",
        "image_key": "mars_hero",
        "explanation": (
            "Surface atmospheric pressure on Mars averages around 6.1 to 6.4 millibars (less than 1% of "
            "Earth's sea-level pressure of ~1,013 millibars). Pressure changes with elevation and varies seasonally."
        ),
        "fact": "Because surface pressure is so low, liquid water generally boils or sublimates quickly rather than staying stable on the surface.",
    },
    {
        "topic": "Gravity",
        "icon": "🪐",
        "image_key": "mars_rover",
        "explanation": (
            "Mars's mean surface gravity is about 3.71 to 3.73 m/s², which is roughly 38% of Earth's "
            "surface gravity (about one-third as strong)."
        ),
        "fact": "A 100 kg rover on Earth still has 100 kg of mass on Mars, even though its weight force is only about 37–38% of its Earth weight.",
    },
    {
        "topic": "Dust storms",
        "icon": "🌀",
        "image_key": "dust_storm",
        "explanation": (
            "Fine iron-oxide dust coats much of Mars. Sunlight warms dust particles suspended in the thin "
            "air, driving local dust devils, regional storms, and occasional global dust storms."
        ),
        "fact": "Even during a severe Martian dust storm, fine dust blocks sunlight and coats solar panels, reducing electrical power.",
    },
    {
        "topic": "Water ice",
        "icon": "❄️",
        "image_key": "mars_spacecraft",
        "explanation": (
            "Substantial water ice exists at Mars's north and south polar ice caps, mixed with dust, as "
            "well as buried beneath the surface in mid-to-high latitudes."
        ),
        "fact": "Mars's polar caps contain both water ice and seasonal dry ice (frozen carbon dioxide).",
    },
    {
        "topic": "Surface geology",
        "icon": "🏔️",
        "image_key": "mars_surface",
        "explanation": (
            "Mars features ancient cratered highlands, vast volcanic plains, giant shield volcanoes like "
            "Olympus Mons, and the Valles Marineris canyon system."
        ),
        "fact": "Olympus Mons is the largest known volcano in the solar system, rising roughly 21–22 km above Mars's reference datum.",
    },
    {
        "topic": "Day and year length",
        "icon": "⏳",
        "image_key": "mars_hero",
        "explanation": (
            "A Martian solar day—called a 'sol'—lasts about 24 hours and 39 minutes. "
            "One Martian year takes about 669–670 sols, or roughly 687 Earth days."
        ),
        "fact": "A single day on Mars is only about 40 minutes longer than a day on Earth, while a Martian year lasts nearly two Earth years.",
    },
    {
        "topic": "Radiation environment",
        "icon": "☢️",
        "image_key": "instruments",
        "explanation": (
            "Mars lacks a strong global magnetic field and has a very thin atmosphere, allowing higher "
            "levels of cosmic rays and solar particles to reach the surface."
        ),
        "fact": "Regolith, rock layers, and subsurface shelters provide natural shielding against space radiation on Mars.",
    },
]

EQUIPMENT_CATALOG: list[dict[str, Any]] = [
    {"id": "hi_res_cam", "category": "Scientific Instruments", "name": "High-resolution camera", "icon": "📷", "image_key": "instruments", "cost_mc": 55, "description": "Captures detailed color and stereo images of rock strata, outcrops, and terrain.", "scientific_purpose": "Identifies sedimentary layers and geological features."},
    {"id": "spectrometer", "category": "Scientific Instruments", "name": "Spectrometer", "icon": "🌈", "image_key": "instruments", "cost_mc": 75, "description": "Analyzes light wavelengths to identify chemical elements and minerals.", "scientific_purpose": "Determines rock composition and atmospheric gas signatures."},
    {"id": "soil_analyzer", "category": "Scientific Instruments", "name": "Soil analysis instrument", "icon": "🧫", "image_key": "instruments", "cost_mc": 85, "description": "Inspects regolith and rock powder for chemistry and potential organics.", "scientific_purpose": "Evaluates past habitability and soil properties."},
    {"id": "weather_sensors", "category": "Scientific Instruments", "name": "Weather monitoring sensors", "icon": "🌡️", "image_key": "dust_storm", "cost_mc": 45, "description": "Measures temperature, wind, pressure, and airborne dust opacity.", "scientific_purpose": "Tracks daily weather and dust storm behavior."},
    {"id": "gpr", "category": "Scientific Instruments", "name": "Ground-penetrating radar", "icon": "📡", "image_key": "mars_surface", "cost_mc": 80, "description": "Sends radar pulses underground to map subsurface rock layers and ice.", "scientific_purpose": "Detects hidden stratigraphy and subsurface water ice."},
    {"id": "solar_panels", "category": "Power Systems", "name": "Solar panels", "icon": "☀️", "image_key": "mars_spacecraft", "cost_mc": 50, "description": "Photovoltaic arrays that generate electricity from sunlight.", "scientific_purpose": "Provides renewable electrical power during daytime."},
    {"id": "radioisotope_power", "category": "Power Systems", "name": "Radioisotope power system", "icon": "🔋", "image_key": "mars_rover", "cost_mc": 130, "description": "Generates continuous electrical power and heat from radioactive decay.", "scientific_purpose": "Operates through nights, polar winters, and dust storms."},
    {"id": "high_gain_antenna", "category": "Communication Systems", "name": "High-gain antenna", "icon": "📶", "image_key": "mars_spacecraft", "cost_mc": 55, "description": "Directional dish antenna for transmitting science data to Earth.", "scientific_purpose": "Sends images and telemetry across interplanetary distances."},
    {"id": "comm_relay", "category": "Communication Systems", "name": "Communication relay system", "icon": "🛰️", "image_key": "mars_hero", "cost_mc": 65, "description": "Uses orbital relay nodes to route commands and data reliably.", "scientific_purpose": "Improves data return volume and link reliability."},
    {"id": "robotic_rover", "category": "Mobility and Exploration", "name": "Robotic rover", "icon": "🚜", "image_key": "mars_rover", "cost_mc": 140, "description": "Wheeled mobile platform designed to traverse rocks and regolith.", "scientific_purpose": "Enables mobile investigation across multiple targets."},
    {"id": "robotic_arm", "category": "Mobility and Exploration", "name": "Robotic arm", "icon": "🦾", "image_key": "mars_rover", "cost_mc": 70, "description": "Articulated arm that positions close-up cameras and contact sensors.", "scientific_purpose": "Allows precise close-range inspection and sample handling."},
    {"id": "drill_system", "category": "Mobility and Exploration", "name": "Drill and sample collection system", "icon": "⛏️", "image_key": "instruments", "cost_mc": 95, "description": "Drill mechanism for extracting rock cores or regolith samples.", "scientific_purpose": "Accesses fresher material beneath weathered surface dust."},
    {"id": "landing_sensors", "category": "Landing and Navigation", "name": "Landing sensors", "icon": "🎯", "image_key": "mars_spacecraft", "cost_mc": 65, "description": "Radar altimeters and descent sensors measuring altitude and speed.", "scientific_purpose": "Supports controlled entry, descent, and touchdown."},
    {"id": "nav_cameras", "category": "Landing and Navigation", "name": "Navigation cameras", "icon": "👁️", "image_key": "mars_surface", "cost_mc": 40, "description": "Wide-angle cameras mapping obstacles, boulders, and slopes.", "scientific_purpose": "Helps steer safely around surface hazards."},
    {"id": "auto_nav", "category": "Landing and Navigation", "name": "Autonomous navigation system", "icon": "🧭", "image_key": "mars_rover", "cost_mc": 75, "description": "Onboard hazard-detection and path-planning software.", "scientific_purpose": "Keeps driving safely despite Earth-Mars signal delays."},
]

FEATURED_FACTS = [
    {"label": "Mean Gravity", "value": "~3.72 m/s²", "detail": "~38% of Earth's gravity"},
    {"label": "Avg. Surface Temp", "value": "~-55 to -63 °C", "detail": "Varies widely by season & time"},
    {"label": "Martian Day (Sol)", "value": "24h 39m", "detail": "Year ≈ 687 Earth days"},
    {"label": "Main Atmosphere", "value": "~95% CO₂", "detail": "Pressure < 1% of Earth's"},
]


# ---------------------------------------------------------------------------
# 2. STYLING & SESSION STATE HELPERS
# ---------------------------------------------------------------------------
def apply_custom_css() -> None:
    """Apply dark space-themed styling."""
    st.markdown(
        """
        <style>
            .stApp {
                background: radial-gradient(circle at top right, #1d1624 0%, #090d16 45%, #05070c 100%);
                color: #eef2f7;
            }
            [data-testid="stSidebar"] {
                background-color: #0c1220;
                border-right: 1px solid rgba(224, 90, 71, 0.25);
            }
            .hero-banner {
                background: linear-gradient(135deg, rgba(26, 18, 29, 0.95) 0%, rgba(14, 23, 38, 0.95) 65%, rgba(140, 47, 35, 0.45) 100%);
                border: 1px solid rgba(224, 90, 71, 0.4);
                border-radius: 16px;
                padding: 1.5rem 1.7rem;
                margin-bottom: 1rem;
            }
            .hero-title {
                font-size: 2rem;
                font-weight: 700;
                color: #ffffff;
                margin-bottom: 0.25rem;
            }
            .hero-tagline {
                font-size: 1.05rem;
                color: #f28b77;
                font-weight: 500;
                margin-bottom: 0.7rem;
            }
            .mission-card {
                background-color: rgba(17, 24, 39, 0.88);
                border: 1px solid rgba(148, 163, 184, 0.2);
                border-radius: 14px;
                padding: 1.1rem 1.2rem;
                margin-bottom: 0.9rem;
            }
            .mission-card-accent {
                background-color: rgba(20, 27, 45, 0.92);
                border: 1px solid rgba(224, 90, 71, 0.35);
                border-radius: 14px;
                padding: 1.15rem 1.25rem;
                margin-bottom: 0.9rem;
            }
            .badge-pill {
                display: inline-block;
                padding: 0.2rem 0.65rem;
                border-radius: 999px;
                font-size: 0.78rem;
                font-weight: 600;
                background-color: rgba(224, 90, 71, 0.2);
                color: #ff9d8a;
                border: 1px solid rgba(224, 90, 71, 0.4);
                margin-bottom: 0.4rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def get_default_budget_allocation() -> dict[str, int]:
    return {category: 0 for category in BUDGET_CATEGORIES}


def init_session_state() -> None:
    """Initialize all Streamlit session state variables."""
    if "active_section" not in st.session_state:
        st.session_state.active_section = "Home Dashboard"
    if "language_mode" not in st.session_state:
        st.session_state.language_mode = "Hinglish (Roman Urdu + English)"
    if "mission_created" not in st.session_state:
        st.session_state.mission_created = False
    if "mission_info" not in st.session_state:
        st.session_state.mission_info = {
            "name": "Ares Horizon I",
            "mission_type": "Rover Exploration",
            "duration_option": "180 days",
            "custom_days": 180,
            "budget_mc": 800,
            "region": "Jezero Crater (Ancient Lakebed & Delta)",
            "notes": "Educational fictional exploration mission.",
        }
    if "selected_objectives" not in st.session_state:
        st.session_state.selected_objectives = ["Study Martian geology", "Investigate water ice"]
    if "selected_equipment" not in st.session_state:
        st.session_state.selected_equipment = [
            "High-resolution camera",
            "Solar panels",
            "High-gain antenna",
            "Robotic rover",
            "Landing sensors",
        ]
    if "budget_allocation" not in st.session_state:
        st.session_state.budget_allocation = get_default_budget_allocation()
    if "ai_objective_explanations" not in st.session_state:
        st.session_state.ai_objective_explanations = ""
    if "ai_mission_analysis" not in st.session_state:
        st.session_state.ai_mission_analysis = ""
    if "simulation_data" not in st.session_state:
        st.session_state.simulation_data = None
    if "mission_report_text" not in st.session_state:
        st.session_state.mission_report_text = ""
    if "space_explorer_ai_answer" not in st.session_state:
        st.session_state.space_explorer_ai_answer = ""
    if "space_explorer_last_query" not in st.session_state:
        st.session_state.space_explorer_last_query = "Stars: Colors, Sizes & Types (Sitaray)"
    if "groq_model" not in st.session_state:
        env_model = os.getenv("GROQ_MODEL", "").strip()
        st.session_state.groq_model = env_model if env_model else DEFAULT_GROQ_MODEL


def navigate_to(section_name: str) -> None:
    if section_name in NAV_SECTIONS:
        st.session_state.active_section = section_name
        st.rerun()


def reset_mission_state() -> None:
    st.session_state.mission_created = False
    st.session_state.mission_info = {
        "name": "",
        "mission_type": "Rover Exploration",
        "duration_option": "90 days",
        "custom_days": 90,
        "budget_mc": 750,
        "region": "Jezero Crater (Ancient Lakebed & Delta)",
        "notes": "",
    }
    st.session_state.selected_objectives = []
    st.session_state.selected_equipment = []
    st.session_state.budget_allocation = get_default_budget_allocation()
    st.session_state.ai_objective_explanations = ""
    st.session_state.ai_mission_analysis = ""
    st.session_state.simulation_data = None
    st.session_state.mission_report_text = ""


def get_duration_label(mission_info: dict[str, Any]) -> str:
    opt = mission_info.get("duration_option", "90 days")
    if opt == "Custom duration":
        return f"Custom duration ({mission_info.get('custom_days', 90)} days)"
    return str(opt)


def calculate_objectives_cost(selected_titles: list[str]) -> int:
    cost_map = {item["title"]: int(item["cost_mc"]) for item in OBJECTIVES_CATALOG}
    return sum(cost_map.get(title, 0) for title in selected_titles)


def calculate_equipment_cost(selected_names: list[str]) -> int:
    cost_map = {item["name"]: int(item["cost_mc"]) for item in EQUIPMENT_CATALOG}
    return sum(cost_map.get(name, 0) for name in selected_names)


def calculate_allocated_budget() -> int:
    return sum(int(val) for val in st.session_state.budget_allocation.values())


def get_language_instruction() -> str:
    """Return prompt instruction matching the user's selected language (English or Hinglish)."""
    mode = st.session_state.get("language_mode", "English")
    if "Hinglish" in mode:
        return (
            "Respond in clear, friendly Hinglish (natural mix of Roman Urdu and simple English "
            "scientific terms, like 'Sitaron ka color temperature par depend karta hai'). "
            "Keep headings clear and easy for a student to understand."
        )
    return "Respond in clear, beginner-friendly English."


# ---------------------------------------------------------------------------
# 3. CUSTOM SPACE VISUAL GENERATOR (STARS, MOON, JUPITER, SUN, SKY)
# ---------------------------------------------------------------------------
def generate_celestial_visual(visual_type: str, custom_label: str = "") -> Image.Image:
    """
    Generate educational space illustrations using Pillow showing:
    - Star colors & relative sizes (Blue Giant, White, Yellow Sun, Orange, Red Giant)
    - Jupiter's banded colors & size vs Earth
    - Moon's craters & grey surface vs Earth
    - Sun's glowing layers & size vs Earth
    - Night Sky with colored stars & Milky Way band
    """
    width, height = 960, 420
    img = Image.new("RGB", (width, height), color=(8, 12, 24))
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()

    # Background starfield
    bg_stars = [
        (40, 35, (255, 255, 255)), (110, 80, (180, 215, 255)), (210, 40, (255, 230, 180)),
        (320, 70, (255, 255, 255)), (470, 30, (255, 200, 170)), (610, 65, (190, 225, 255)),
        (760, 42, (255, 255, 255)), (890, 85, (255, 220, 170)), (920, 35, (180, 215, 255)),
        (75, 370, (255, 255, 255)), (840, 365, (255, 210, 175)), (510, 380, (185, 220, 255)),
    ]
    for sx, sy, scol in bg_stars:
        draw.ellipse((sx - 2, sy - 2, sx + 2, sy + 2), fill=scol)

    if visual_type == "stars_comparison":
        draw.text((30, 20), "STAR COLORS & RELATIVE SIZES (TEMPERATURE GUIDE)", fill=(255, 255, 255), font=font)
        draw.text((30, 38), "Blue = Sabse Garam (~30,000 C) | Yellow = Medium (Sun ~5,500 C) | Red = Cooler (~3,000 C)", fill=(180, 200, 225), font=font)

        stars_data = [
            ("Red Dwarf", "Red / Small", 110, 235, 22, (225, 75, 60)),
            ("Sun (Yellow)", "Yellow / Medium", 260, 235, 38, (255, 215, 70)),
            ("Sirius (White)", "Blue-White / Bright", 440, 235, 52, (215, 238, 255)),
            ("Rigel (Blue Giant)", "Blue / Very Hot & Huge", 645, 235, 72, (95, 168, 255)),
            ("Betelgeuse", "Red Supergiant (Giant!)", 845, 235, 92, (235, 95, 55)),
        ]
        for name, desc, cx, cy, r, col in stars_data:
            # Outer glow
            glow = tuple(min(255, int(c * 0.45)) for c in col)
            draw.ellipse((cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8), fill=glow)
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
            draw.text((cx - 42, 345), name, fill=(255, 255, 255), font=font)
            draw.text((cx - 50, 363), desc, fill=(180, 198, 220), font=font)

    elif visual_type == "jupiter":
        draw.text((30, 20), "JUPITER — GAS GIANT COLORS, BANDS & SIZE VS EARTH", fill=(255, 255, 255), font=font)
        cx, cy, r = 340, 220, 130
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(216, 184, 142))
        # Cloud bands
        bands = [
            (-90, -68, (184, 122, 78)),
            (-52, -28, (235, 218, 192)),
            (-15, 18, (176, 108, 66)),
            (32, 58, (228, 205, 175)),
            (70, 92, (168, 102, 64)),
        ]
        for y1, y2, bcol in bands:
            half_w = int((r**2 - ((y1 + y2) / 2) ** 2) ** 0.5) - 4
            if half_w > 10:
                draw.rectangle((cx - half_w, cy + y1, cx + half_w, cy + y2), fill=bcol)
        # Great Red Spot
        draw.ellipse((cx + 22, cy + 28, cx + 74, cy + 56), fill=(205, 78, 52))
        draw.text((cx + 85, cy + 36), "<- Great Red Spot (Giant Storm)", fill=(255, 185, 165), font=font)

        # Earth comparison
        ex, ey, er = 720, 235, 14
        draw.ellipse((ex - er, ey - er, ex + er, ey + er), fill=(65, 145, 235))
        draw.text((665, 265), "Earth (11x smaller width)", fill=(165, 210, 255), font=font)
        draw.text((635, 150), "Colors: Cream, Orange & Rust", fill=(235, 210, 180), font=font)

    elif visual_type == "moon":
        draw.text((30, 20), "THE MOON (CHAND) — GREY CRATERED SURFACE & SIZE VS EARTH", fill=(255, 255, 255), font=font)
        cx, cy, r = 310, 220, 105
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(168, 174, 184))
        craters = [
            (cx - 35, cy - 30, 24, (130, 136, 146)),
            (cx + 28, cy - 20, 30, (122, 128, 138)),
            (cx - 15, cy + 35, 20, (135, 141, 151)),
            (cx + 40, cy + 32, 15, (128, 134, 144)),
            (cx - 55, cy + 10, 14, (140, 146, 156)),
        ]
        for x, y, cr, ccol in craters:
            draw.ellipse((x - cr, y - cr, x + cr, y + cr), fill=ccol)
        draw.text((225, 345), "Moon: Silvery-Grey Dust & Craters", fill=(220, 226, 235), font=font)

        ex, ey, er = 680, 220, 48
        draw.ellipse((ex - er, ey - er, ex + er, ey + er), fill=(58, 138, 228))
        draw.ellipse((ex - 20, ey - 18, ex + 12, ey + 15), fill=(76, 175, 110))
        draw.text((610, 285), "Earth (~4x wider than Moon)", fill=(175, 215, 255), font=font)

    elif visual_type == "sun":
        draw.text((30, 20), "THE SUN (SURAJ) — YELLOW-WHITE STAR & MASSIVE SCALE", fill=(255, 255, 255), font=font)
        cx, cy, r = 310, 220, 135
        draw.ellipse((cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18), fill=(140, 75, 20))
        draw.ellipse((cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8), fill=(235, 145, 35))
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 220, 85))
        draw.text((215, 372), "Sun: ~5,500 C Surface | ~15M C Core", fill=(255, 235, 165), font=font)

        ex, ey = 710, 225
        draw.ellipse((ex - 4, ey - 4, ex + 4, ey + 4), fill=(80, 165, 255))
        draw.text((645, 245), "<- Earth (109x smaller width!)", fill=(175, 215, 255), font=font)

    else:  # night_sky or custom space query
        title_txt = custom_label.upper() if custom_label else "NIGHT SKY, COLORED STARS & MILKY WAY"
        draw.text((30, 20), f"SPACE & SKY VIEW: {title_txt[:52]}", fill=(255, 255, 255), font=font)
        # Milky Way diagonal glow
        for step in range(0, 760, 14):
            mx = 100 + step
            my = 320 - int(step * 0.32)
            draw.ellipse((mx - 45, my - 22, mx + 45, my + 22), fill=(36, 46, 78))
        # Colored bright stars
        bright_stars = [
            (220, 150, 7, (115, 185, 255), "Blue Hot Star"),
            (450, 210, 8, (255, 225, 110), "Yellow Star"),
            (690, 140, 9, (240, 110, 75), "Red Giant Star"),
            (560, 95, 6, (235, 245, 255), "White Star"),
        ]
        for bx, by, br, bcol, blabel in bright_stars:
            draw.ellipse((bx - br, by - br, bx + br, by + br), fill=bcol)
            draw.text((bx - 30, by + 14), blabel, fill=(220, 230, 245), font=font)
        draw.text((30, 375), "Night Sky shows stars of different colors, sizes, and distances across our galaxy.", fill=(185, 205, 230), font=font)

    return img


def create_fallback_image(
    title: str,
    subtitle: str,
    accent_hex: str = "#E05A47",
    width: int = 900,
    height: int = 420,
) -> Image.Image:
    """Create a space-themed fallback image using Pillow."""
    img = Image.new("RGB", (width, height), color=(12, 18, 32))
    draw = ImageDraw.Draw(img)
    star_coords = [(60, 50), (140, 95), (260, 45), (390, 80), (530, 55), (680, 90), (810, 48)]
    for sx, sy in star_coords:
        draw.ellipse((sx - 2, sy - 2, sx + 2, sy + 2), fill=(226, 232, 240))
    accent_rgb = tuple(int(accent_hex.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))
    draw.ellipse((-180, height - 170, width + 180, height + 260), fill=accent_rgb)
    draw.ellipse((-180, height - 150, width + 180, height + 280), fill=(110, 38, 28))
    font_large = ImageFont.load_default()
    draw.text((40, 155), title.upper(), fill=(255, 255, 255), font=font_large)
    draw.text((40, 180), subtitle, fill=(226, 232, 240), font=font_large)
    return img


@st.cache_data(show_spinner=False, ttl=3600)
def fetch_image_bytes(image_key: str) -> bytes:
    meta = IMAGE_SOURCES.get(
        image_key,
        {"url": "", "title": "MARS EXPLORATION", "subtitle": "Educational Visual", "accent": "#E05A47"},
    )
    url = meta.get("url", "")
    if url:
        try:
            headers = {"User-Agent": "MarsMissionSimulatorAI/1.0 (Educational App)"}
            response = requests.get(url, timeout=IMAGE_REQUEST_TIMEOUT, headers=headers)
            response.raise_for_status()
            pil_img = Image.open(io.BytesIO(response.content)).convert("RGB")
            buf = io.BytesIO()
            pil_img.save(buf, format="PNG")
            return buf.getvalue()
        except Exception:
            pass
    fallback = create_fallback_image(
        title=meta.get("title", "MARS EXPLORATION"),
        subtitle=meta.get("subtitle", "Educational Visual"),
        accent_hex=meta.get("accent", "#E05A47"),
    )
    buf = io.BytesIO()
    fallback.save(buf, format="PNG")
    return buf.getvalue()


def render_section_image(image_key: str, caption: str) -> None:
    try:
        img_bytes = fetch_image_bytes(image_key)
        st.image(img_bytes, caption=caption, use_container_width=True)
    except Exception:
        fallback = create_fallback_image("MARS MISSION", caption)
        st.image(fallback, caption=caption, use_container_width=True)


# ---------------------------------------------------------------------------
# 4. GROQ API INTEGRATION (SUPPORTS ENGLISH & HINGLISH)
# ---------------------------------------------------------------------------
def get_groq_api_key() -> str:
    try:
        if "GROQ_API_KEY" in st.secrets and str(st.secrets["GROQ_API_KEY"]).strip():
            return str(st.secrets["GROQ_API_KEY"]).strip()
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "").strip()


def call_groq_chat(system_prompt: str, user_prompt: str, temperature: float = 0.5) -> tuple[bool, str]:
    api_key = get_groq_api_key()
    if not api_key:
        return (
            False,
            "GROQ_API_KEY is not configured. Add GROQ_API_KEY to your local .env file "
            "or to Streamlit Community Cloud Secrets.",
        )

    model_name = st.session_state.get("groq_model", DEFAULT_GROQ_MODEL).strip() or DEFAULT_GROQ_MODEL
    lang_rule = get_language_instruction()
    full_system_prompt = f"{system_prompt}\n\nLanguage Instruction: {lang_rule}"

    try:
        client = Groq(api_key=api_key, timeout=30.0)
        completion = client.chat.completions.create(
            model=model_name,
            temperature=temperature,
            messages=[
                {"role": "system", "content": full_system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        if not completion or not getattr(completion, "choices", None):
            return False, "The AI service returned an empty response structure."
        content = completion.choices[0].message.content
        if not content or not str(content).strip():
            return False, "The AI returned an empty response. Please try again."
        return True, str(content).strip()
    except RateLimitError:
        return False, "Groq API rate limit reached. Please wait a moment and try again."
    except APIConnectionError:
        return False, "Network connection error while reaching the Groq API."
    except APIError as exc:
        return False, f"Groq API error ({getattr(exc, 'status_code', 'service')}): please retry shortly."
    except Exception:
        return False, "An unexpected error occurred while contacting the AI service."


def ask_space_explorer_ai(topic_or_question: str) -> tuple[bool, str]:
    """Answer questions about Moon, Jupiter, Sun, stars, sky, or any space topic in English or Hinglish."""
    system_prompt = (
        "You are a friendly astronomy and space science educator for beginners. "
        "The user may write in English or Hinglish (Roman Urdu + English, e.g., 'stars kitne bary hoty hain aur kis color k hoty hain'). "
        "Understand their question accurately and explain:\n"
        "1. What it is (Simple overview)\n"
        "2. Color & Visual Appearance (Kis color ka dikhta hai aur kyun)\n"
        "3. Size & Scale Comparison (Kitna bada hai Earth ya Sun ke muqable mein)\n"
        "4. Key Scientific Facts & Interesting Trivia\n"
        "Use accurate astronomy facts and never invent fake numbers."
    )
    user_prompt = f"Explain this space/sky topic clearly for a beginner: {topic_or_question}"
    return call_groq_chat(system_prompt=system_prompt, user_prompt=user_prompt, temperature=0.45)


def build_mission_context_payload() -> str:
    info = st.session_state.mission_info
    duration_str = get_duration_label(info)
    total_budget = int(info.get("budget_mc", 0))
    allocated = calculate_allocated_budget()
    remaining = total_budget - allocated
    obj_cost = calculate_objectives_cost(st.session_state.selected_objectives)
    eq_cost = calculate_equipment_cost(st.session_state.selected_equipment)
    alloc_lines = [f"  - {cat}: {amt} MC" for cat, amt in st.session_state.budget_allocation.items()]

    return (
        f"Mission Name: {info.get('name', 'Unnamed Mission')}\n"
        f"Mission Type: {info.get('mission_type', 'Rover Exploration')}\n"
        f"Mission Duration: {duration_str}\n"
        f"Exploration Region: {info.get('region', 'Jezero Crater')}\n"
        f"Total Fictional Budget: {total_budget} MC\n"
        f"Total Allocated Category Budget: {allocated} MC (Remaining: {remaining} MC)\n"
        f"Estimated Fictional Objectives Cost: {obj_cost} MC\n"
        f"Estimated Fictional Equipment Cost: {eq_cost} MC\n"
        f"Selected Objectives ({len(st.session_state.selected_objectives)}): "
        f"{', '.join(st.session_state.selected_objectives) if st.session_state.selected_objectives else 'None selected'}\n"
        f"Selected Equipment ({len(st.session_state.selected_equipment)}): "
        f"{', '.join(st.session_state.selected_equipment) if st.session_state.selected_equipment else 'None selected'}\n"
        f"Budget Category Allocations:\n" + "\n".join(alloc_lines)
    )


def run_ai_mission_analysis() -> tuple[bool, str]:
    system_prompt = (
        "You are an educational Mars mission planning assistant. "
        "Distinguish fictional Mission Credit (MC) assumptions from established Mars science. "
        "Never claim a fictional simulation is an official NASA mission prediction."
    )
    context = build_mission_context_payload()
    user_prompt = (
        "Analyze this fictional Mars mission with these 8 numbered sections:\n"
        "1. Mission overview\n2. Mission feasibility discussion\n3. Scientific strengths\n"
        "4. Potential challenges\n5. Equipment suitability\n6. Budget assessment\n"
        "7. Environmental considerations\n8. Suggestions for improving the mission\n\n"
        f"{context}"
    )
    return call_groq_chat(system_prompt=system_prompt, user_prompt=user_prompt, temperature=0.45)


def run_ai_objective_explanations(objectives: list[str]) -> tuple[bool, str]:
    system_prompt = "You are a friendly planetary science educator explaining Mars science objectives to beginners."
    user_prompt = (
        "Explain in 2-3 clear sentences why each selected Mars objective is scientifically interesting:\n"
        + "\n".join(f"- {obj}" for obj in objectives)
    )
    return call_groq_chat(system_prompt=system_prompt, user_prompt=user_prompt, temperature=0.4)


def parse_simulation_output(raw_text: str) -> dict[str, Any]:
    stages = [
        ("Mission Preparation", "Pre-launch checks, payload calibration, and flight readiness.", "Completed"),
        ("Launch & Transit", "Departure trajectory, deep-space navigation, and ~6–9 month cruise.", "Completed"),
        ("Arrival at Mars", "Orbit insertion or entry, descent, and landing/deployment sequence.", "Completed"),
        ("Exploration & Science", "Traversing targets, operating instruments, and gathering data.", "Active / In Progress"),
        ("Environmental Challenges", "Handling dust, temperature swings, comm delays, or terrain.", "Monitored"),
        ("Final Mission Outcome", "Overall scientific return and mission summary.", "Evaluated"),
    ]
    default_events = [
        {"title": "Dust storm affects solar power", "category": "Environmental Event", "status": "Caution", "detail": "Atmospheric dust reduces sunlight reaching solar arrays, requiring power conservation."},
        {"title": "Communication delay affects operations", "category": "Operations Event", "status": "Info", "detail": "One-way radio signals between Earth and Mars take several minutes, favoring onboard autonomy."},
        {"title": "Scientific equipment collects interesting data", "category": "Science Discovery", "status": "Success", "detail": "Selected instruments capture high-value observations matching mission goals."},
        {"title": "A rover encounters difficult terrain", "category": "Mobility / Landing Event", "status": "Warning", "detail": "Rocky slopes or sand ripples require route re-planning or cautious maneuvering."},
        {"title": "A planned objective requires an alternative approach", "category": "Decision Event", "status": "Adaptable", "detail": "Changing conditions prompt mission planners to adjust sampling order while preserving science."},
    ]
    return {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "narrative": raw_text,
        "stages": stages,
        "events": default_events,
        "progress_pct": 88,
    }


def run_interactive_mission_simulation() -> tuple[bool, dict[str, Any] | str]:
    system_prompt = (
        "You are an educational Mars mission simulator engine. Generate a fictional educational "
        "simulation scenario—never real-time Mars events or official NASA predictions."
    )
    context = build_mission_context_payload()
    user_prompt = (
        "Create a fictional educational Mars mission simulation covering preparation, launch/transit, "
        "arrival, landing (if applicable), exploration, scientific observations, environmental challenges "
        "(dust storm, communication delay, interesting data, difficult terrain, alternative objective approach), "
        "progress, and final outcome:\n\n" + context
    )
    ok, result = call_groq_chat(system_prompt=system_prompt, user_prompt=user_prompt, temperature=0.6)
    if not ok:
        return False, result
    return True, parse_simulation_output(result)


def build_mission_report_text() -> str:
    info = st.session_state.mission_info
    duration_str = get_duration_label(info)
    total_budget = int(info.get("budget_mc", 0))
    allocated = calculate_allocated_budget()
    remaining = total_budget - allocated
    obj_cost = calculate_objectives_cost(st.session_state.selected_objectives)
    eq_cost = calculate_equipment_cost(st.session_state.selected_equipment)

    objectives_list = "\n".join(f"  - {o}" for o in st.session_state.selected_objectives) or "  - None selected"
    equipment_list = "\n".join(f"  - {e}" for e in st.session_state.selected_equipment) or "  - None selected"
    budget_breakdown = "\n".join(f"  - {c}: {a} MC" for c, a in st.session_state.budget_allocation.items())
    ai_analysis_text = st.session_state.ai_mission_analysis.strip() or "Not generated yet."
    sim_data = st.session_state.simulation_data
    sim_section = sim_data.get("narrative", "") if sim_data else "Simulation not launched yet."

    return (
        "====================================================================\n"
        "MARS MISSION SIMULATOR & SPACE EXPLORER AI — MISSION REPORT\n"
        "====================================================================\n"
        f"1. MISSION NAME: {info.get('name', 'Unnamed Mission')}\n"
        f"2. MISSION TYPE: {info.get('mission_type', 'Rover Exploration')}\n"
        f"3. MISSION OBJECTIVES (Est. {obj_cost} MC):\n{objectives_list}\n\n"
        f"4. SELECTED EQUIPMENT (Est. {eq_cost} MC):\n{equipment_list}\n\n"
        f"5. DURATION & REGION: {duration_str} | {info.get('region', 'Jezero Crater')}\n\n"
        f"6. FICTIONAL BUDGET SUMMARY:\n"
        f"   Available: {total_budget} MC | Allocated: {allocated} MC | Remaining: {remaining} MC\n"
        f"{budget_breakdown}\n\n"
        f"7. MARS ENVIRONMENT: Thin ~95% CO2 atmosphere, ~6.1-6.4 mbar pressure, ~3.72 m/s² gravity, ~24h 39m sol.\n\n"
        f"8. AI MISSION ANALYSIS:\n{ai_analysis_text}\n\n"
        f"9. SIMULATION EVENTS & NARRATIVE:\n{sim_section}\n\n"
        "10. FINAL EDUCATIONAL OUTCOME: Fictional educational mission plan compiled for learning.\n"
        "11. RECOMMENDATIONS: Keep allocations within budget and match power/comms to Martian conditions.\n"
        "====================================================================\n"
    )


# ---------------------------------------------------------------------------
# 5. VISUALIZATIONS (PLOTLY)
# ---------------------------------------------------------------------------
def render_budget_visualizations(total_budget: int, allocation: dict[str, int]) -> None:
    df_budget = pd.DataFrame({"Category": list(allocation.keys()), "Allocated_MC": [int(v) for v in allocation.values()]})
    allocated_total = int(df_budget["Allocated_MC"].sum())
    utilization_pct = (allocated_total / total_budget * 100.0) if total_budget > 0 else 0.0

    col_left, col_right = st.columns(2)
    with col_left:
        non_zero = df_budget[df_budget["Allocated_MC"] > 0]
        if non_zero.empty:
            st.info("Allocate Mission Credits to categories to view the pie chart.")
        else:
            fig_pie = px.pie(non_zero, names="Category", values="Allocated_MC", title="Budget Distribution (MC)", hole=0.35)
            fig_pie.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#eef2f7")
            st.plotly_chart(fig_pie, use_container_width=True)

    with col_right:
        fig_bar = px.bar(df_budget, x="Allocated_MC", y="Category", orientation="h", title="Budget by Category (MC)")
        fig_bar.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#eef2f7", yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_bar, use_container_width=True)

    fig_gauge = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=round(utilization_pct, 1),
            number={"suffix": "%"},
            title={"text": "Budget Utilization (%)"},
            gauge={"axis": {"range": [0, max(120, round(utilization_pct + 10, 0))]}, "bar": {"color": "#E05A47" if utilization_pct > 100 else "#4EA8DE"}},
        )
    )
    fig_gauge.update_layout(height=250, paper_bgcolor="rgba(0,0,0,0)", font_color="#eef2f7")
    st.plotly_chart(fig_gauge, use_container_width=True)


def render_dashboard_charts() -> None:
    col1, col2 = st.columns(2)
    with col1:
        df_obj = pd.DataFrame([
            {"Objective": item["title"], "Cost_MC": item["cost_mc"], "Status": "Selected" if item["title"] in st.session_state.selected_objectives else "Available"}
            for item in OBJECTIVES_CATALOG
        ])
        fig_obj = px.bar(df_obj, x="Cost_MC", y="Objective", color="Status", orientation="h", title="Objective Cost & Status")
        fig_obj.update_layout(height=300, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#eef2f7", yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_obj, use_container_width=True)

    with col2:
        cat_counts: dict[str, int] = {}
        for eq in EQUIPMENT_CATALOG:
            cat_counts.setdefault(eq["category"], 0)
            if eq["name"] in st.session_state.selected_equipment:
                cat_counts[eq["category"]] += 1
        df_eq = pd.DataFrame({"Category": list(cat_counts.keys()), "Selected": list(cat_counts.values())})
        fig_eq = px.bar(df_eq, x="Category", y="Selected", title="Selected Equipment by Category")
        fig_eq.update_layout(height=300, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#eef2f7")
        st.plotly_chart(fig_eq, use_container_width=True)


# ---------------------------------------------------------------------------
# 6. PAGE SECTIONS
# ---------------------------------------------------------------------------
def render_home_dashboard() -> None:
    info = st.session_state.mission_info
    total_budget = int(info.get("budget_mc", 0))
    allocated_budget = calculate_allocated_budget()
    utilization_pct = (allocated_budget / total_budget * 100.0) if total_budget > 0 else 0.0
    status_label = "Active Mission Ready" if st.session_state.mission_created else "Draft / Setup Mode"

    st.markdown(
        f"""
        <div class="hero-banner">
            <div class="badge-pill">MISSION CONTROL & SPACE EXPLORER • ENGLISH + HINGLISH</div>
            <div class="hero-title">{APP_TITLE}</div>
            <div class="hero-tagline">"{APP_TAGLINE}"</div>
            <p style="color:#dbe4f0; margin-bottom:0;">
                Plan fictional Mars missions, explore Moon, Jupiter, Sun, Stars & Night Sky with visual
                color/size diagrams, and ask questions in English or Hinglish (Roman Urdu)!
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_hero_img, col_hero_side = st.columns([1.4, 1])
    with col_hero_img:
        render_section_image("mars_hero", "Mars planetary context & exploration planning view")
    with col_hero_side:
        st.markdown('<div class="mission-card-accent">', unsafe_allow_html=True)
        st.subheader("Quick Launch")
        st.write(f"**Mission:** {info.get('name') or 'Not named yet'}")
        st.write(f"**Language:** {st.session_state.language_mode}")
        if st.button("Start New Mars Mission", type="primary", use_container_width=True):
            reset_mission_state()
            st.session_state.active_section = "Create Mission"
            st.rerun()
        if st.button("🔭 Explore Moon, Jupiter, Sun & Stars", use_container_width=True):
            navigate_to("Solar System, Stars & Sky")
        st.markdown("</div>", unsafe_allow_html=True)

    st.divider()
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Available Budget", f"{total_budget} MC")
    k2.metric("Mission Status", status_label)
    k3.metric("Selected Objectives", len(st.session_state.selected_objectives))
    k4.metric("Selected Equipment", len(st.session_state.selected_equipment))
    k5.metric("Budget Utilization", f"{utilization_pct:.1f}%")

    st.divider()
    st.subheader("Key Mars Facts")
    f_cols = st.columns(4)
    for idx, fact in enumerate(FEATURED_FACTS):
        with f_cols[idx]:
            st.markdown('<div class="mission-card">', unsafe_allow_html=True)
            st.caption(fact["label"])
            st.markdown(f"### {fact['value']}")
            st.write(fact["detail"])
            st.markdown("</div>", unsafe_allow_html=True)

    st.subheader("Quick Navigation")
    q1, q2, q3, q4 = st.columns(4)
    if q1.button("🔭 Solar System & Stars", use_container_width=True):
        navigate_to("Solar System, Stars & Sky")
    if q2.button("🛠️ Create Mission", use_container_width=True):
        navigate_to("Create Mission")
    if q3.button("💰 Budget Manager", use_container_width=True):
        navigate_to("Budget Manager")
    if q4.button("🚀 Mission Simulator", use_container_width=True):
        navigate_to("Mission Simulator")

    st.divider()
    render_dashboard_charts()


def render_solar_system_and_sky() -> None:
    """New Interactive Section: Explore Moon, Jupiter, Sun, Stars & Sky with visual diagrams and Hinglish support."""
    st.header("🔭 Solar System, Stars & Sky Explorer")
    st.write(
        "Yahan aap **Moon, Jupiter, Sun, Stars (sitaron ke colors aur sizes), aur Night Sky** dekh sakti hain, "
        "visual diagram mein unka rang aur size compare kar sakti hain, aur **English ya Hinglish** mein kuch bhi pooch sakti hain!"
    )

    tab_browse, tab_search = st.tabs(["🪐 Explore Celestial Objects & Visuals", "🔍 Search Any Star, Planet or Sky Topic"])

    with tab_browse:
        selected_obj_name = st.selectbox(
            "Select a Space Object or Sky Topic:",
            options=list(SPACE_OBJECTS_CATALOG.keys()),
        )
        obj_info = SPACE_OBJECTS_CATALOG[selected_obj_name]

        # Generate custom visual diagram showing color & size
        visual_img = generate_celestial_visual(obj_info["visual_type"], selected_obj_name)
        st.image(visual_img, caption=f"Visual Color & Size Guide: {selected_obj_name}", use_container_width=True)

        c1, c2, c3 = st.columns(3)
        c1.info(f"**Color & Look:**\n\n{obj_info['color_desc']}")
        c2.info(f"**Size & Scale:**\n\n{obj_info['size_desc']}")
        c3.info(f"**Temperature:**\n\n{obj_info['temp_desc']}")

        st.markdown('<div class="mission-card">', unsafe_allow_html=True)
        st.subheader("Overview")
        if "Hinglish" in st.session_state.language_mode:
            st.write(obj_info["summary_hi"])
        else:
            st.write(obj_info["summary_en"])
        st.markdown("</div>", unsafe_allow_html=True)

        if st.button(f"Ask AI for Detailed Explanation about {selected_obj_name}", type="primary"):
            with st.spinner("AI explanation tayyar ho rahi hai..."):
                ok, reply = ask_space_explorer_ai(selected_obj_name)
            if ok:
                st.session_state.space_explorer_ai_answer = reply
                st.session_state.space_explorer_last_query = selected_obj_name
            else:
                st.error(reply)

    with tab_search:
        st.write(
            "Apna sawal English ya Hinglish mein likhein — jaise: "
            "*'Stars kitne bary hoty hain aur kis color k hoty hain?'*, *'Jupiter ke moons kitne hain?'*, ya *'Saturn rings kya hain?'*"
        )
        user_query = st.text_input(
            "Search Planet, Star, Moon, Sun, or Sky Question:",
            placeholder="e.g., Sitaray kis color ke hotay hain aur sabse bada star kaunsa hai?",
        )

        # Quick suggestion buttons
        s_col1, s_col2, s_col3 = st.columns(3)
        if s_col1.button("✨ Stars Color & Size"):
            user_query = "Stars kis color ke hotay hain aur kitne bary hotay hain?"
        if s_col2.button("🌕 Moon Facts"):
            user_query = "Moon (Chand) kaisa dikhta hai aur us par kya hai?"
        if s_col3.button("🪐 Jupiter & Moons"):
            user_query = "Jupiter planet kitna bada hai aur us ka color kaisa hai?"

        if st.button("Search & Generate Visual + AI Answer", type="primary") or user_query:
            if not user_query.strip():
                st.warning("Pehle koi topic ya sawal likhein.")
            else:
                q_lower = user_query.lower()
                if "moon" in q_lower or "chand" in q_lower:
                    v_type = "moon"
                elif "jupiter" in q_lower:
                    v_type = "jupiter"
                elif "sun" in q_lower or "suraj" in q_lower:
                    v_type = "sun"
                elif "star" in q_lower or "sitara" in q_lower or "sitaray" in q_lower:
                    v_type = "stars_comparison"
                else:
                    v_type = "night_sky"

                custom_img = generate_celestial_visual(v_type, user_query)
                st.image(custom_img, caption=f"Visual Illustration for: {user_query}", use_container_width=True)

                with st.spinner("Groq AI jawab likh raha hai..."):
                    ok, reply = ask_space_explorer_ai(user_query)
                if ok:
                    st.session_state.space_explorer_ai_answer = reply
                    st.session_state.space_explorer_last_query = user_query
                else:
                    st.error(reply)

    if st.session_state.space_explorer_ai_answer:
        st.divider()
        st.markdown('<div class="mission-card-accent">', unsafe_allow_html=True)
        st.subheader(f"AI Explanation: {st.session_state.space_explorer_last_query}")
        st.markdown(st.session_state.space_explorer_ai_answer)
        st.markdown("</div>", unsafe_allow_html=True)


def render_create_mission() -> None:
    st.header("🛠️ Create Mission")
    info = st.session_state.mission_info
    with st.form("mission_creator_form"):
        col_a, col_b = st.columns(2)
        with col_a:
            mission_name = st.text_input("Mission Name *", value=info.get("name", ""))
            mission_type = st.selectbox("Mission Type *", MISSION_TYPES, index=MISSION_TYPES.index(info.get("mission_type", MISSION_TYPES[0])))
            duration_option = st.selectbox("Mission Duration *", DURATION_OPTIONS, index=DURATION_OPTIONS.index(info.get("duration_option", DURATION_OPTIONS[1])))
            custom_days = st.number_input("Custom Duration (Days)", min_value=1, max_value=2000, value=int(info.get("custom_days", 120)))
        with col_b:
            budget_mc = st.number_input("Mission Budget (Mission Credits - MC) *", min_value=100, max_value=5000, value=int(info.get("budget_mc", 800)), step=25)
            region = st.selectbox("Exploration Region *", MARS_REGIONS, index=MARS_REGIONS.index(info.get("region", MARS_REGIONS[0])))
            notes = st.text_area("Mission Notes (Optional)", value=info.get("notes", ""), height=105)

        all_obj_titles = [item["title"] for item in OBJECTIVES_CATALOG]
        chosen_objectives = st.multiselect("Select Mission Objectives", all_obj_titles, default=[t for t in st.session_state.selected_objectives if t in all_obj_titles])
        submitted = st.form_submit_button("Save Mission Configuration", type="primary")

    if submitted:
        if not mission_name.strip() or not chosen_objectives:
            st.error("Mission Name aur kam az kam aik Objective zaroor select karein.")
        else:
            st.session_state.mission_info = {
                "name": mission_name.strip(),
                "mission_type": mission_type,
                "duration_option": duration_option,
                "custom_days": int(custom_days),
                "budget_mc": int(budget_mc),
                "region": region,
                "notes": notes.strip(),
            }
            st.session_state.selected_objectives = chosen_objectives
            st.session_state.mission_created = True
            st.success(f"Mission '{mission_name.strip()}' save ho gaya!")


def render_mission_objectives() -> None:
    st.header("🎯 Mission Objectives")
    updated_selection: list[str] = []
    cols = st.columns(2)
    for idx, obj in enumerate(OBJECTIVES_CATALOG):
        with cols[idx % 2]:
            st.markdown('<div class="mission-card">', unsafe_allow_html=True)
            render_section_image(obj["image_key"], obj["title"])
            st.markdown(f"### {obj['icon']} {obj['title']}")
            st.write(obj["summary"])
            st.write(f"**Estimated Fictional Cost:** {obj['cost_mc']} MC")
            if st.checkbox(f"Select '{obj['title']}'", value=obj["title"] in st.session_state.selected_objectives, key=f"obj_cb_{obj['id']}"):
                updated_selection.append(obj["title"])
            st.markdown("</div>", unsafe_allow_html=True)

    st.session_state.selected_objectives = updated_selection
    st.metric("Estimated Objectives Cost", f"{calculate_objectives_cost(updated_selection)} MC")

    if st.button("Explain Selected Objectives with AI", type="primary"):
        if not updated_selection:
            st.warning("Pehle koi objective select karein.")
        else:
            with st.spinner("AI explanation generate ho rahi hai..."):
                ok, text = run_ai_objective_explanations(updated_selection)
            if ok:
                st.session_state.ai_objective_explanations = text
            else:
                st.error(text)

    if st.session_state.ai_objective_explanations:
        st.markdown('<div class="mission-card-accent">', unsafe_allow_html=True)
        st.markdown(st.session_state.ai_objective_explanations)
        st.markdown("</div>", unsafe_allow_html=True)


def render_budget_manager() -> None:
    st.header("💰 Mission Budget Manager")
    total_budget = int(st.session_state.mission_info.get("budget_mc", 800))
    current_alloc = dict(st.session_state.budget_allocation)
    proposed_alloc: dict[str, int] = {}

    left_col, right_col = st.columns(2)
    for idx, category in enumerate(BUDGET_CATEGORIES):
        target_col = left_col if idx % 2 == 0 else right_col
        with target_col:
            proposed_alloc[category] = int(
                st.slider(category, 0, total_budget, min(int(current_alloc.get(category, 0)), total_budget), step=10, key=f"budget_slider_{idx}")
            )

    if sum(proposed_alloc.values()) > total_budget:
        st.error(f"Budget limit ({total_budget} MC) se zyada allocation ho rahi hai! Sliders kam karein.")
        active_alloc = current_alloc if sum(current_alloc.values()) <= total_budget else get_default_budget_allocation()
    else:
        st.session_state.budget_allocation = proposed_alloc
        active_alloc = proposed_alloc

    allocated = sum(active_alloc.values())
    b1, b2, b3 = st.columns(3)
    b1.metric("Available Budget", f"{total_budget} MC")
    b2.metric("Allocated Budget", f"{allocated} MC")
    b3.metric("Remaining Budget", f"{total_budget - allocated} MC")
    render_budget_visualizations(total_budget, active_alloc)


def render_mars_environment() -> None:
    st.header("🌌 Mars Environment Explorer")
    topic_names = [item["topic"] for item in ENVIRONMENT_TOPICS]
    selected_topic = st.selectbox("Filter Topic", ["All Topics"] + topic_names)
    topics_to_show = ENVIRONMENT_TOPICS if selected_topic == "All Topics" else [t for t in ENVIRONMENT_TOPICS if t["topic"] == selected_topic]

    for item in topics_to_show:
        st.markdown('<div class="mission-card">', unsafe_allow_html=True)
        c_img, c_txt = st.columns([1, 1.8])
        with c_img:
            render_section_image(item["image_key"], item["topic"])
        with c_txt:
            st.markdown(f"### {item['icon']} {item['topic']}")
            st.write(item["explanation"])
            st.info(f"**Interesting Fact:** {item['fact']}")
        st.markdown("</div>", unsafe_allow_html=True)


def render_equipment_selection() -> None:
    st.header("🧰 Equipment Selection")
    categories = ["Scientific Instruments", "Power Systems", "Communication Systems", "Mobility and Exploration", "Landing and Navigation"]
    selected_set = set(st.session_state.selected_equipment)

    for cat in categories:
        st.subheader(cat)
        cols = st.columns(2)
        for idx, eq in enumerate([e for e in EQUIPMENT_CATALOG if e["category"] == cat]):
            with cols[idx % 2]:
                st.markdown('<div class="mission-card">', unsafe_allow_html=True)
                render_section_image(eq["image_key"], eq["name"])
                st.markdown(f"#### {eq['icon']} {eq['name']}")
                st.write(eq["description"])
                st.write(f"**Cost:** {eq['cost_mc']} MC")
                if st.checkbox(f"Include {eq['name']}", value=eq["name"] in selected_set, key=f"eq_cb_{eq['id']}"):
                    selected_set.add(eq["name"])
                else:
                    selected_set.discard(eq["name"])
                st.markdown("</div>", unsafe_allow_html=True)

    st.session_state.selected_equipment = [eq["name"] for eq in EQUIPMENT_CATALOG if eq["name"] in selected_set]
    st.metric("Total Selected Equipment Cost", f"{calculate_equipment_cost(st.session_state.selected_equipment)} MC")


def render_ai_mission_advisor() -> None:
    st.header("🤖 AI Mission Advisor")
    st.code(build_mission_context_payload(), language="text")
    if st.button("Analyze Mission with AI", type="primary"):
        with st.spinner("AI Mission Advisor analysis tayyar kar raha hai..."):
            ok, response_text = run_ai_mission_analysis()
        if ok:
            st.session_state.ai_mission_analysis = response_text
        else:
            st.error(response_text)

    if st.session_state.ai_mission_analysis:
        st.markdown('<div class="mission-card-accent">', unsafe_allow_html=True)
        st.markdown(st.session_state.ai_mission_analysis)
        st.markdown("</div>", unsafe_allow_html=True)


def render_mission_simulator() -> None:
    st.header("🚀 Mission Simulator")
    c1, c2 = st.columns(2)
    if c1.button("Launch Mission Simulation", type="primary", use_container_width=True):
        with st.spinner("Mission simulation chal rahi hai..."):
            ok, result = run_interactive_mission_simulation()
        if ok and isinstance(result, dict):
            st.session_state.simulation_data = result
        else:
            st.error(str(result))
    if c2.button("Restart Simulation", use_container_width=True):
        st.session_state.simulation_data = None

    sim = st.session_state.simulation_data
    if sim:
        st.progress(int(sim.get("progress_pct", 88)) / 100.0)
        st.subheader("Scenario Events")
        for ev in sim.get("events", []):
            st.markdown(f"- **[{ev['status']}] {ev['title']}:** {ev['detail']}")
        st.subheader("Simulation Narrative")
        st.markdown(sim.get("narrative", ""))


def render_mission_report() -> None:
    st.header("📄 Mission Report")
    if st.button("Generate Mission Report", type="primary"):
        st.session_state.mission_report_text = build_mission_report_text()
    if st.session_state.mission_report_text:
        st.download_button("Download Mission Report (.txt)", st.session_state.mission_report_text, "mars_mission_report.txt", "text/plain", type="primary")
        st.text_area("Report Preview", st.session_state.mission_report_text, height=420)


# ---------------------------------------------------------------------------
# 7. SIDEBAR & MAIN ENTRYPOINT
# ---------------------------------------------------------------------------
def render_sidebar() -> None:
    with st.sidebar:
        st.markdown("## 🔴 Space & Mars Explorer AI")
        st.caption(APP_TAGLINE)
        st.divider()

        # Language Selector (Hinglish & English)
        st.session_state.language_mode = st.selectbox(
            "🌐 AI Explanation Language",
            options=["Hinglish (Roman Urdu + English)", "English"],
            index=0 if "Hinglish" in st.session_state.language_mode else 1,
        )

        current_section = st.session_state.active_section
        selected_section = st.radio(
            "Navigation",
            options=NAV_SECTIONS,
            index=NAV_SECTIONS.index(current_section) if current_section in NAV_SECTIONS else 0,
        )
        if selected_section != current_section:
            st.session_state.active_section = selected_section
            st.rerun()

        st.divider()
        with st.expander("AI Model Settings"):
            model_input = st.text_input("Groq Model Name", value=st.session_state.groq_model)
            if model_input.strip():
                st.session_state.groq_model = model_input.strip()

        if st.button("Reset All Data", use_container_width=True):
            reset_mission_state()
            st.session_state.active_section = "Home Dashboard"
            st.rerun()


def main() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon="🔴", layout="wide")
    apply_custom_css()
    init_session_state()
    render_sidebar()

    section = st.session_state.active_section
    if section == "Home Dashboard":
        render_home_dashboard()
    elif section == "Solar System, Stars & Sky":
        render_solar_system_and_sky()
    elif section == "Create Mission":
        render_create_mission()
    elif section == "Mission Objectives":
        render_mission_objectives()
    elif section == "Budget Manager":
        render_budget_manager()
    elif section == "Mars Environment":
        render_mars_environment()
    elif section == "Equipment Selection":
        render_equipment_selection()
    elif section == "AI Mission Advisor":
        render_ai_mission_advisor()
    elif section == "Mission Simulator":
        render_mission_simulator()
    elif section == "Mission Report":
        render_mission_report()


if __name__ == "__main__":
    main()
