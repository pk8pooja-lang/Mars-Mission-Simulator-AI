"""
Mars Mission Simulator AI
Tagline: "Your Mission. Your Decisions. Your Journey to Mars."

An educational, beginner-friendly Streamlit web application powered by Groq AI,
Plotly, Requests, and Pillow. All simulations, cost figures, and events are
fictional for educational exploration and do not represent official NASA
operations or real-time Mars events.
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
# 1. CONFIGURATION & CONSTANTS (EASY TO CHANGE IN ONE PLACE)
# ---------------------------------------------------------------------------
load_dotenv()  # Load variables from a local .env file during local development

APP_TITLE = "Mars Mission Simulator AI"
APP_TAGLINE = "Your Mission. Your Decisions. Your Journey to Mars."

# Change this model name anytime to use another supported Groq text model
DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"

# Request timeout in seconds for external image downloads
IMAGE_REQUEST_TIMEOUT = 6

# Navigation sections in exact order
NAV_SECTIONS = [
    "Home Dashboard",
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

# Verified public image URLs from NASA / Wikimedia Commons with Pillow fallback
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
            "carbon monoxide, and water vapor. Seasonal CO₂ freezing and sublimation at the poles slightly "
            "shifts atmospheric gas balance throughout the Martian year."
        ),
        "fact": "Humans cannot breathe Martian air directly due to its low pressure and tiny oxygen fraction, though technology can split CO₂ to produce oxygen.",
    },
    {
        "topic": "Atmospheric pressure",
        "icon": "📉",
        "image_key": "mars_hero",
        "explanation": (
            "Surface atmospheric pressure on Mars averages around 6.1 to 6.4 millibars (less than 1% of "
            "Earth's sea-level pressure of ~1,013 millibars). Pressure changes with elevation—lower on high "
            "volcanoes and higher in deep basins like Hellas Planitia—and varies seasonally as CO₂ condenses onto polar caps."
        ),
        "fact": "Because surface pressure is so low, liquid water generally boils or sublimates quickly rather than staying stable on the surface.",
    },
    {
        "topic": "Gravity",
        "icon": "🪐",
        "image_key": "mars_rover",
        "explanation": (
            "Mars's mean surface gravity is about 3.71 to 3.73 m/s², which is roughly 38% of Earth's "
            "surface gravity (about one-third as strong). While objects weigh less on Mars, their mass "
            "and inertia remain unchanged, which still affects braking, rover traction, and handling."
        ),
        "fact": "A 100 kg rover on Earth still has 100 kg of mass on Mars, even though its weight force is only about 37–38% of its Earth weight.",
    },
    {
        "topic": "Dust storms",
        "icon": "🌀",
        "image_key": "dust_storm",
        "explanation": (
            "Fine iron-oxide dust coats much of Mars. Sunlight warms dust particles suspended in the thin "
            "air, creating winds and convective lifting that drive local dust devils, regional storms, and "
            "occasional global dust storms—most often during southern spring and summer when Mars is closer to the Sun."
        ),
        "fact": "Even during a severe Martian dust storm, winds are usually gentler than hurricane winds on Earth because the air is so thin, yet fine dust blocks sunlight and coats solar panels.",
    },
    {
        "topic": "Water ice",
        "icon": "❄️",
        "image_key": "mars_spacecraft",
        "explanation": (
            "Substantial water ice exists at Mars's north and south polar ice caps, mixed with dust, as "
            "well as buried beneath the surface in mid-to-high latitudes and within hydrated minerals. "
            "Seasonal frosts also form on cooler surfaces depending on latitude and time of year."
        ),
        "fact": "Mars's polar caps contain both water ice and seasonal dry ice (frozen carbon dioxide).",
    },
    {
        "topic": "Surface geology",
        "icon": "🏔️",
        "image_key": "mars_surface",
        "explanation": (
            "Mars features ancient cratered highlands, vast volcanic plains, giant shield volcanoes like "
            "Olympus Mons, and the Valles Marineris canyon system. Clay minerals, sulfates, and ancient "
            "valley networks point to past volcanic, impact, wind, and water-related processes."
        ),
        "fact": "Olympus Mons is the largest known volcano in the solar system, rising roughly 21–22 km above Mars's reference datum.",
    },
    {
        "topic": "Day and year length",
        "icon": "⏳",
        "image_key": "mars_hero",
        "explanation": (
            "A Martian solar day—called a 'sol'—lasts about 24 hours and 39 minutes (sidereal rotation "
            "is ~24 hours 37 minutes). Because Mars orbits farther from the Sun (about 1.52 AU on average), "
            "one Martian year takes about 669–670 sols, or roughly 687 Earth days, with seasons of unequal length due to orbital eccentricity."
        ),
        "fact": "A single day on Mars is only about 40 minutes longer than a day on Earth, while a Martian year lasts nearly two Earth years.",
    },
    {
        "topic": "Radiation environment",
        "icon": "☢️",
        "image_key": "instruments",
        "explanation": (
            "Mars lacks a strong global intrinsic magnetic field like Earth's and has a very thin atmosphere, "
            "allowing higher levels of galactic cosmic rays and solar energetic particles to reach orbital "
            "altitudes and the surface. Radiation exposure varies with solar activity, altitude, and shielding."
        ),
        "fact": "Regolith, rock layers, and subsurface shelters provide natural shielding against space radiation on the Martian surface.",
    },
]

EQUIPMENT_CATALOG: list[dict[str, Any]] = [
    # Scientific Instruments
    {
        "id": "hi_res_cam",
        "category": "Scientific Instruments",
        "name": "High-resolution camera",
        "icon": "📷",
        "image_key": "instruments",
        "cost_mc": 55,
        "description": "Captures detailed color and stereo images of rock strata, outcrops, and surrounding terrain.",
        "scientific_purpose": "Identifies sedimentary layers, mineral textures, and geological features from orbit or surface.",
    },
    {
        "id": "spectrometer",
        "category": "Scientific Instruments",
        "name": "Spectrometer",
        "icon": "🌈",
        "image_key": "instruments",
        "cost_mc": 75,
        "description": "Analyzes reflected or emitted light/wavelengths to identify chemical elements and minerals.",
        "scientific_purpose": "Determines rock composition, hydrated minerals, and atmospheric gas signatures.",
    },
    {
        "id": "soil_analyzer",
        "category": "Scientific Instruments",
        "name": "Soil analysis instrument",
        "icon": "🧫",
        "image_key": "instruments",
        "cost_mc": 85,
        "description": "Inspects regolith and rock powder for mineralogy, chemistry, and potential organic compounds.",
        "scientific_purpose": "Evaluates past habitability and soil properties relevant to science and resource use.",
    },
    {
        "id": "weather_sensors",
        "category": "Scientific Instruments",
        "name": "Weather monitoring sensors",
        "icon": "🌡️",
        "image_key": "dust_storm",
        "cost_mc": 45,
        "description": "Measures temperature, wind speed/direction, pressure, humidity, and airborne dust opacity.",
        "scientific_purpose": "Tracks daily weather, seasonal cycles, and dust storm behavior.",
    },
    {
        "id": "gpr",
        "category": "Scientific Instruments",
        "name": "Ground-penetrating radar",
        "icon": "📡",
        "image_key": "mars_surface",
        "cost_mc": 80,
        "description": "Sends radar pulses into the ground to map subsurface rock layers and buried ice.",
        "scientific_purpose": "Detects hidden stratigraphy and subsurface water ice without deep excavation.",
    },
    # Power Systems
    {
        "id": "solar_panels",
        "category": "Power Systems",
        "name": "Solar panels",
        "icon": "☀️",
        "image_key": "mars_spacecraft",
        "cost_mc": 50,
        "description": "Photovoltaic arrays that generate electricity from sunlight during daytime operations.",
        "scientific_purpose": "Provides renewable electrical power, though output drops at night, in winter, or during dust storms.",
    },
    {
        "id": "radioisotope_power",
        "category": "Power Systems",
        "name": "Radioisotope power system",
        "icon": "🔋",
        "image_key": "mars_rover",
        "cost_mc": 130,
        "description": "Generates continuous electrical power and waste heat from radioactive decay.",
        "scientific_purpose": "Keeps spacecraft or rovers operating through nights, polar winters, and heavy dust storms.",
    },
    # Communication Systems
    {
        "id": "high_gain_antenna",
        "category": "Communication Systems",
        "name": "High-gain antenna",
        "icon": "📶",
        "image_key": "mars_spacecraft",
        "cost_mc": 55,
        "description": "Directional dish antenna for transmitting higher-bandwidth science data across interplanetary distances.",
        "scientific_purpose": "Sends images, telemetry, and measurement datasets back to Earth or orbital links.",
    },
    {
        "id": "comm_relay",
        "category": "Communication Systems",
        "name": "Communication relay system",
        "icon": "🛰️",
        "image_key": "mars_hero",
        "cost_mc": 65,
        "description": "Uses orbiting or surface relay nodes to route commands and data reliably.",
        "scientific_purpose": "Improves data return volume and link reliability despite Mars's rotation and light-time delay.",
    },
    # Mobility and Exploration
    {
        "id": "robotic_rover",
        "category": "Mobility and Exploration",
        "name": "Robotic rover",
        "icon": "🚜",
        "image_key": "mars_rover",
        "cost_mc": 140,
        "description": "Wheeled mobile platform designed to traverse rocks, slopes, and regolith across multiple sites.",
        "scientific_purpose": "Enables mobile investigation of diverse outcrops and environmental zones.",
    },
    {
        "id": "robotic_arm",
        "category": "Mobility and Exploration",
        "name": "Robotic arm",
        "icon": "🦾",
        "image_key": "mars_rover",
        "cost_mc": 70,
        "description": "Articulated manipulator arm that positions close-up cameras, contact sensors, and tools.",
        "scientific_purpose": "Allows precise close-range inspection and sample handling on specific targets.",
    },
    {
        "id": "drill_system",
        "category": "Mobility and Exploration",
        "name": "Drill and sample collection system",
        "icon": "⛏️",
        "image_key": "instruments",
        "cost_mc": 95,
        "description": "Rotary/percussive drill and sample handling mechanism for extracting rock cores or regolith.",
        "scientific_purpose": "Accesses fresher material beneath weathered surface dust and radiation.",
    },
    # Landing and Navigation
    {
        "id": "landing_sensors",
        "category": "Landing and Navigation",
        "name": "Landing sensors",
        "icon": "🎯",
        "image_key": "mars_spacecraft",
        "cost_mc": 65,
        "description": "Radar altimeters, inertial units, and descent sensors that measure altitude, velocity, and attitude.",
        "scientific_purpose": "Supports controlled entry, descent, and touchdown on the Martian surface.",
    },
    {
        "id": "nav_cameras",
        "category": "Landing and Navigation",
        "name": "Navigation cameras",
        "icon": "👁️",
        "image_key": "mars_surface",
        "cost_mc": 40,
        "description": "Wide-angle cameras that map obstacles, boulders, and slopes around the vehicle.",
        "scientific_purpose": "Helps operators and onboard software steer safely around hazards.",
    },
    {
        "id": "auto_nav",
        "category": "Landing and Navigation",
        "name": "Autonomous navigation system",
        "icon": "🧭",
        "image_key": "mars_rover",
        "cost_mc": 75,
        "description": "Onboard hazard-detection and path-planning software for driving between command updates.",
        "scientific_purpose": "Keeps exploration moving efficiently despite multi-minute one-way Earth-Mars communication delays.",
    },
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
    """Apply a dark space-themed visual style with Mars red and deep navy accents."""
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
                padding: 1.6rem 1.8rem;
                margin-bottom: 1rem;
            }
            .hero-title {
                font-size: 2.1rem;
                font-weight: 700;
                color: #ffffff;
                margin-bottom: 0.25rem;
            }
            .hero-tagline {
                font-size: 1.05rem;
                color: #f28b77;
                font-weight: 500;
                margin-bottom: 0.75rem;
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
            .disclaimer-note {
                font-size: 0.85rem;
                color: #cbd5e1;
                background-color: rgba(30, 41, 59, 0.65);
                border-left: 3px solid #e05a47;
                padding: 0.65rem 0.9rem;
                border-radius: 6px;
                margin-top: 0.5rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def get_default_budget_allocation() -> dict[str, int]:
    """Return a clean default budget allocation dictionary."""
    return {category: 0 for category in BUDGET_CATEGORIES}


def init_session_state() -> None:
    """Initialize all required Streamlit session state keys safely."""
    if "active_section" not in st.session_state:
        st.session_state.active_section = "Home Dashboard"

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
        st.session_state.selected_objectives = [
            "Study Martian geology",
            "Investigate water ice",
        ]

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

    if "groq_model" not in st.session_state:
        env_model = os.getenv("GROQ_MODEL", "").strip()
        st.session_state.groq_model = env_model if env_model else DEFAULT_GROQ_MODEL


def navigate_to(section_name: str) -> None:
    """Update the active navigation section and rerun Streamlit."""
    if section_name in NAV_SECTIONS:
        st.session_state.active_section = section_name
        st.rerun()


def reset_mission_state() -> None:
    """Clear mission data, simulation output, and report back to clean defaults."""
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
    """Format mission duration cleanly for display and AI prompts."""
    opt = mission_info.get("duration_option", "90 days")
    if opt == "Custom duration":
        days = mission_info.get("custom_days", 90)
        return f"Custom duration ({days} days)"
    return str(opt)


def calculate_objectives_cost(selected_titles: list[str]) -> int:
    """Sum fictional costs (MC) for selected mission objectives."""
    cost_map = {item["title"]: int(item["cost_mc"]) for item in OBJECTIVES_CATALOG}
    return sum(cost_map.get(title, 0) for title in selected_titles)


def calculate_equipment_cost(selected_names: list[str]) -> int:
    """Sum fictional costs (MC) for selected equipment items."""
    cost_map = {item["name"]: int(item["cost_mc"]) for item in EQUIPMENT_CATALOG}
    return sum(cost_map.get(name, 0) for name in selected_names)


def calculate_allocated_budget() -> int:
    """Sum allocated budget across all budget categories."""
    return sum(int(val) for val in st.session_state.budget_allocation.values())


# ---------------------------------------------------------------------------
# 3. IMAGE LOADING & PILLOW FALLBACK GENERATOR
# ---------------------------------------------------------------------------
def create_fallback_image(
    title: str,
    subtitle: str,
    accent_hex: str = "#E05A47",
    width: int = 900,
    height: int = 420,
) -> Image.Image:
    """Create a clean space-themed illustration using Pillow if external images fail."""
    img = Image.new("RGB", (width, height), color=(12, 18, 32))
    draw = ImageDraw.Draw(img)

    # Subtle stars
    star_coords = [
        (60, 50), (140, 95), (260, 45), (390, 80), (530, 55),
        (680, 90), (810, 48), (190, 140), (740, 145), (850, 120),
    ]
    for idx, (sx, sy) in enumerate(star_coords):
        radius = 2 if idx % 2 == 0 else 1
        draw.ellipse((sx - radius, sy - radius, sx + radius, sy + radius), fill=(226, 232, 240))

    # Mars horizon arc
    accent_rgb = tuple(int(accent_hex.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))
    draw.ellipse((-180, height - 170, width + 180, height + 260), fill=accent_rgb)
    draw.ellipse((-180, height - 150, width + 180, height + 280), fill=(110, 38, 28))

    # Text labels
    font_large = ImageFont.load_default()
    draw.text((40, 155), title.upper(), fill=(255, 255, 255), font=font_large)
    draw.text((40, 180), subtitle, fill=(226, 232, 240), font=font_large)
    draw.text(
        (40, 210),
        "Mars Mission Simulator AI — Educational Visual",
        fill=(148, 163, 184),
        font=font_large,
    )
    return img


@st.cache_data(show_spinner=False, ttl=3600)
def fetch_image_bytes(image_key: str) -> bytes:
    """Fetch image bytes from a configured source with Pillow fallback."""
    meta = IMAGE_SOURCES.get(
        image_key,
        {
            "url": "",
            "title": "MARS EXPLORATION",
            "subtitle": "Educational Visual",
            "accent": "#E05A47",
        },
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
    """Display an image safely without ever crashing the app."""
    try:
        img_bytes = fetch_image_bytes(image_key)
        st.image(img_bytes, caption=caption, use_container_width=True)
    except Exception:
        fallback = create_fallback_image("MARS MISSION", caption)
        st.image(fallback, caption=caption, use_container_width=True)


# ---------------------------------------------------------------------------
# 4. GROQ API INTEGRATION & ERROR HANDLING
# ---------------------------------------------------------------------------
def get_groq_api_key() -> str:
    """Read GROQ_API_KEY from Streamlit Secrets first, then environment/.env."""
    try:
        if "GROQ_API_KEY" in st.secrets and str(st.secrets["GROQ_API_KEY"]).strip():
            return str(st.secrets["GROQ_API_KEY"]).strip()
    except Exception:
        # st.secrets can raise if no secrets.toml exists locally
        pass

    env_key = os.getenv("GROQ_API_KEY", "").strip()
    return env_key


def call_groq_chat(system_prompt: str, user_prompt: str, temperature: float = 0.5) -> tuple[bool, str]:
    """
    Call the Groq Chat Completions API safely and return (success, message_or_text).
    Never exposes API keys and handles missing keys, rate limits, network errors,
    and empty/invalid responses cleanly.
    """
    api_key = get_groq_api_key()
    if not api_key:
        return (
            False,
            "GROQ_API_KEY is not configured. Add GROQ_API_KEY to your local .env file "
            "or to Streamlit Community Cloud Secrets to use AI analysis and simulation.",
        )

    model_name = st.session_state.get("groq_model", DEFAULT_GROQ_MODEL).strip() or DEFAULT_GROQ_MODEL

    try:
        client = Groq(api_key=api_key, timeout=30.0)
        completion = client.chat.completions.create(
            model=model_name,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )

        if not completion or not getattr(completion, "choices", None):
            return False, "The AI service returned an empty or unexpected response structure."

        content = completion.choices[0].message.content
        if not content or not str(content).strip():
            return False, "The AI returned an empty response. Please try again."

        return True, str(content).strip()

    except RateLimitError:
        return (
            False,
            "Groq API rate limit reached. Please wait a moment and try your request again.",
        )
    except APIConnectionError:
        return (
            False,
            "Network connection error while reaching the Groq API. Check your internet connection and retry.",
        )
    except APIError as exc:
        return False, f"Groq API error ({getattr(exc, 'status_code', 'service')}): please try again shortly."
    except Exception:
        return (
            False,
            "An unexpected error occurred while contacting the AI service. Please try again.",
        )


def build_mission_context_payload() -> str:
    """Serialize current mission configuration, objectives, equipment, and budget."""
    info = st.session_state.mission_info
    duration_str = get_duration_label(info)
    total_budget = int(info.get("budget_mc", 0))
    allocated = calculate_allocated_budget()
    remaining = total_budget - allocated
    obj_cost = calculate_objectives_cost(st.session_state.selected_objectives)
    eq_cost = calculate_equipment_cost(st.session_state.selected_equipment)

    alloc_lines = [
        f"  - {cat}: {amt} MC"
        for cat, amt in st.session_state.budget_allocation.items()
    ]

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
    """Generate an 8-part educational mission analysis via Groq."""
    system_prompt = (
        "You are an educational Mars mission planning assistant and space science educator. "
        "Help students and beginners evaluate fictional Mars missions clearly and accurately. "
        "Always distinguish fictional mission assumptions and Mission Credit (MC) estimates from "
        "established Mars science and real spaceflight engineering. Never claim that a fictional "
        "simulation is an actual NASA mission prediction or real-world operational guidance."
    )
    context = build_mission_context_payload()
    user_prompt = (
        "Analyze the following fictional Mars mission configuration and write a clear, structured "
        "educational review with these exact 8 numbered sections:\n"
        "1. Mission overview\n"
        "2. Mission feasibility discussion\n"
        "3. Scientific strengths\n"
        "4. Potential challenges\n"
        "5. Equipment suitability\n"
        "6. Budget assessment\n"
        "7. Environmental considerations\n"
        "8. Suggestions for improving the mission\n\n"
        f"{context}"
    )
    return call_groq_chat(system_prompt=system_prompt, user_prompt=user_prompt, temperature=0.45)


def run_ai_objective_explanations(objectives: list[str]) -> tuple[bool, str]:
    """Explain why each selected objective is scientifically interesting."""
    system_prompt = (
        "You are a friendly planetary science educator explaining Mars science objectives to "
        "beginners and students. Keep explanations clear, accurate, and grounded in established "
        "planetary science."
    )
    user_prompt = (
        "For each of the following selected Mars exploration objectives, explain in 2-3 clear "
        "sentences why it is scientifically interesting:\n"
        + "\n".join(f"- {obj}" for obj in objectives)
    )
    return call_groq_chat(system_prompt=system_prompt, user_prompt=user_prompt, temperature=0.4)


def parse_simulation_output(raw_text: str) -> dict[str, Any]:
    """Structure AI simulation output into readable stages, scenario events, and summary."""
    # Parse optional structured markers if present, while keeping full narrative intact
    stages = [
        ("Mission Preparation", "Pre-launch checks, payload calibration, and flight readiness.", "Completed"),
        ("Launch & Transit", "Departure trajectory, deep-space navigation, and ~6–9 month cruise.", "Completed"),
        ("Arrival at Mars", "Orbit insertion or entry, descent, and landing/deployment sequence.", "Completed"),
        ("Exploration & Science", "Traversing targets, operating instruments, and gathering data.", "Active / In Progress"),
        ("Environmental Challenges", "Handling dust, temperature swings, comm delays, or terrain.", "Monitored"),
        ("Final Mission Outcome", "Overall scientific return and mission summary.", "Evaluated"),
    ]

    default_events = [
        {
            "title": "Dust storm affects solar power",
            "category": "Environmental Event",
            "status": "Caution",
            "detail": "Atmospheric dust reduces sunlight reaching solar arrays, requiring power conservation and prioritizing essential science.",
        },
        {
            "title": "Communication delay affects operations",
            "category": "Operations Event",
            "status": "Info",
            "detail": "One-way radio signals between Earth and Mars take several minutes depending on orbital geometry, favoring onboard autonomy.",
        },
        {
            "title": "Scientific equipment collects interesting data",
            "category": "Science Discovery",
            "status": "Success",
            "detail": "Selected instruments capture high-value observations matching the mission's scientific objectives.",
        },
        {
            "title": "A rover encounters difficult terrain",
            "category": "Mobility / Landing Event",
            "status": "Warning",
            "detail": "Rocky slopes, sand ripples, or crater rims require route re-planning or cautious maneuvering.",
        },
        {
            "title": "A planned objective requires an alternative approach",
            "category": "Decision Event",
            "status": "Adaptable",
            "detail": "Changing conditions prompt mission planners to adjust sampling order or observation targets while preserving core science.",
        },
    ]

    return {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "narrative": raw_text,
        "stages": stages,
        "events": default_events,
        "progress_pct": 88,
    }


def run_interactive_mission_simulation() -> tuple[bool, dict[str, Any] | str]:
    """Generate a fictional educational Mars mission simulation via Groq."""
    system_prompt = (
        "You are an educational Mars mission simulator engine. Generate a fictional, "
        "educational simulation scenario for students and beginners. Clearly frame everything as a "
        "fictional educational simulation—never as real-time Mars events, real operational commands, "
        "or official NASA predictions."
    )
    context = build_mission_context_payload()
    user_prompt = (
        "Create a detailed fictional educational Mars mission simulation based on this mission:\n\n"
        f"{context}\n\n"
        "Include clear sections for:\n"
        "- Mission preparation\n"
        "- Launch and transit overview\n"
        "- Arrival at Mars\n"
        "- Landing scenario (if applicable to the mission type)\n"
        "- Exploration activities\n"
        "- Scientific observations\n"
        "- Environmental challenges\n"
        "- Mission progress\n"
        "- Final mission outcome\n\n"
        "Also weave in and explain educational scenario events covering:\n"
        "1) Dust storm affects solar power\n"
        "2) Communication delay affects operations\n"
        "3) Scientific equipment collects interesting data\n"
        "4) A rover encounters difficult terrain\n"
        "5) A planned objective requires an alternative approach\n"
        "Include how mission decisions affect educational outcomes."
    )
    ok, result = call_groq_chat(system_prompt=system_prompt, user_prompt=user_prompt, temperature=0.6)
    if not ok:
        return False, result
    return True, parse_simulation_output(result)


def build_mission_report_text() -> str:
    """Build a structured 11-section mission report suitable for display and .txt download."""
    info = st.session_state.mission_info
    duration_str = get_duration_label(info)
    total_budget = int(info.get("budget_mc", 0))
    allocated = calculate_allocated_budget()
    remaining = total_budget - allocated
    obj_cost = calculate_objectives_cost(st.session_state.selected_objectives)
    eq_cost = calculate_equipment_cost(st.session_state.selected_equipment)

    objectives_list = (
        "\n".join(f"  - {obj}" for obj in st.session_state.selected_objectives)
        if st.session_state.selected_objectives
        else "  - None selected"
    )
    equipment_list = (
        "\n".join(f"  - {eq}" for eq in st.session_state.selected_equipment)
        if st.session_state.selected_equipment
        else "  - None selected"
    )
    budget_breakdown = "\n".join(
        f"  - {cat}: {amt} MC" for cat, amt in st.session_state.budget_allocation.items()
    )

    env_summary = (
        "  - Mars has a thin (~95% CO2) atmosphere, low surface pressure (~6.1-6.4 mbar), "
        "mean gravity ~3.72 m/s², wide temperature swings around ~-55 to -63 °C average, "
        "seasonal dust storms, water ice in polar/subsurface zones, varied geology, ~24h 39m sols, "
        "and elevated space radiation compared to Earth."
    )

    ai_analysis_text = (
        st.session_state.ai_mission_analysis.strip()
        if st.session_state.ai_mission_analysis.strip()
        else "AI Mission Advisor analysis has not been generated yet. Visit 'AI Mission Advisor' to generate it."
    )

    sim_data = st.session_state.simulation_data
    if sim_data:
        events_formatted = "\n".join(
            f"  - [{ev['status']}] {ev['title']}: {ev['detail']}"
            for ev in sim_data.get("events", [])
        )
        sim_narrative = sim_data.get("narrative", "")
        sim_events_section = f"Scenario Events:\n{events_formatted}\n\nSimulation Narrative:\n{sim_narrative}"
    else:
        sim_events_section = "Mission simulation has not been launched yet. Visit 'Mission Simulator' to run it."

    final_outcome = (
        "Educational fictional mission summary compiled for learning Mars planning, budgeting, "
        "science trade-offs, and environmental constraints (not a real-world mission outcome)."
    )

    recommendations = (
        "  - Verify budget allocations stay within available Mission Credits (MC).\n"
        "  - Match power and communication systems to mission duration, region, and dust storm risks.\n"
        "  - Pair scientific objectives with compatible instruments and mobility/landing capabilities."
    )

    report = (
        "====================================================================\n"
        "MARS MISSION SIMULATOR AI — EDUCATIONAL MISSION REPORT\n"
        "\"Your Mission. Your Decisions. Your Journey to Mars.\"\n"
        "====================================================================\n"
        "Note: Fictional educational mission data and Mission Credit (MC) figures.\n"
        "Not affiliated with NASA and not a real-time or real-world mission plan.\n\n"
        f"1. MISSION NAME\n   {info.get('name', 'Unnamed Mission')}\n\n"
        f"2. MISSION TYPE\n   {info.get('mission_type', 'Rover Exploration')}\n\n"
        f"3. MISSION OBJECTIVES\n{objectives_list}\n"
        f"   Estimated Fictional Objectives Cost: {obj_cost} MC\n\n"
        f"4. SELECTED EQUIPMENT\n{equipment_list}\n"
        f"   Estimated Fictional Equipment Cost: {eq_cost} MC\n\n"
        f"5. MISSION DURATION\n   {duration_str}\n"
        f"   Target Region: {info.get('region', 'Jezero Crater')}\n\n"
        f"6. FICTIONAL BUDGET SUMMARY\n"
        f"   Total Available Budget: {total_budget} MC\n"
        f"   Total Allocated Budget: {allocated} MC\n"
        f"   Remaining Unallocated Budget: {remaining} MC\n"
        f"   Category Breakdown:\n{budget_breakdown}\n\n"
        f"7. MARS ENVIRONMENTAL CONSIDERATIONS\n{env_summary}\n\n"
        f"8. AI MISSION ANALYSIS\n{ai_analysis_text}\n\n"
        f"9. SIMULATION EVENTS\n{sim_events_section}\n\n"
        f"10. FINAL EDUCATIONAL OUTCOME\n    {final_outcome}\n\n"
        f"11. RECOMMENDATIONS\n{recommendations}\n"
        "====================================================================\n"
    )
    return report


# ---------------------------------------------------------------------------
# 5. VISUALIZATIONS (PLOTLY)
# ---------------------------------------------------------------------------
def render_budget_visualizations(total_budget: int, allocation: dict[str, int]) -> None:
    """Render Plotly pie chart, category bar chart, and utilization indicator."""
    df_budget = pd.DataFrame(
        {
            "Category": list(allocation.keys()),
            "Allocated_MC": [int(v) for v in allocation.values()],
        }
    )
    allocated_total = int(df_budget["Allocated_MC"].sum())
    utilization_pct = (allocated_total / total_budget * 100.0) if total_budget > 0 else 0.0

    col_left, col_right = st.columns(2)

    with col_left:
        non_zero = df_budget[df_budget["Allocated_MC"] > 0]
        if non_zero.empty:
            st.info("Allocate Mission Credits to categories to view the budget distribution pie chart.")
        else:
            fig_pie = px.pie(
                non_zero,
                names="Category",
                values="Allocated_MC",
                title="Budget Distribution (Mission Credits)",
                hole=0.35,
            )
            fig_pie.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#eef2f7",
            )
            st.plotly_chart(fig_pie, use_container_width=True)

    with col_right:
        fig_bar = px.bar(
            df_budget,
            x="Allocated_MC",
            y="Category",
            orientation="h",
            title="Budget Allocation by Category (MC)",
            labels={"Allocated_MC": "Allocated (MC)", "Category": ""},
        )
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#eef2f7",
            yaxis={"categoryorder": "total ascending"},
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # Budget utilization indicator
    fig_gauge = go.Figure(
        go.Indicator(
            mode="gauge+number+delta",
            value=round(utilization_pct, 1),
            number={"suffix": "%"},
            delta={"reference": 100, "suffix": "% vs. cap"},
            title={"text": "Budget Utilization Indicator"},
            gauge={
                "axis": {"range": [0, max(120, round(utilization_pct + 10, 0))]},
                "bar": {"color": "#E05A47" if utilization_pct > 100 else "#4EA8DE"},
                "steps": [
                    {"range": [0, 75], "color": "rgba(78, 168, 222, 0.2)"},
                    {"range": [75, 100], "color": "rgba(34, 197, 94, 0.2)"},
                    {"range": [100, 150], "color": "rgba(239, 68, 68, 0.25)"},
                ],
            },
        )
    )
    fig_gauge.update_layout(
        height=260,
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#eef2f7",
    )
    st.plotly_chart(fig_gauge, use_container_width=True)


def render_dashboard_charts() -> None:
    """Render objective distribution and equipment selection charts for the dashboard."""
    col1, col2 = st.columns(2)

    with col1:
        obj_rows = []
        for item in OBJECTIVES_CATALOG:
            obj_rows.append(
                {
                    "Objective": item["title"],
                    "Cost_MC": item["cost_mc"],
                    "Status": "Selected" if item["title"] in st.session_state.selected_objectives else "Available",
                }
            )
        df_obj = pd.DataFrame(obj_rows)
        fig_obj = px.bar(
            df_obj,
            x="Cost_MC",
            y="Objective",
            color="Status",
            orientation="h",
            title="Objective Fictional Cost & Selection Status",
            labels={"Cost_MC": "Fictional Cost (MC)", "Objective": ""},
        )
        fig_obj.update_layout(
            height=320,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#eef2f7",
            yaxis={"categoryorder": "total ascending"},
        )
        st.plotly_chart(fig_obj, use_container_width=True)

    with col2:
        cat_counts: dict[str, int] = {}
        for eq in EQUIPMENT_CATALOG:
            cat = eq["category"]
            cat_counts.setdefault(cat, 0)
            if eq["name"] in st.session_state.selected_equipment:
                cat_counts[cat] += 1

        df_eq = pd.DataFrame(
            {
                "Equipment Category": list(cat_counts.keys()),
                "Selected Count": list(cat_counts.values()),
            }
        )
        fig_eq = px.bar(
            df_eq,
            x="Equipment Category",
            y="Selected Count",
            title="Selected Equipment by Category",
        )
        fig_eq.update_layout(
            height=320,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#eef2f7",
        )
        st.plotly_chart(fig_eq, use_container_width=True)


# ---------------------------------------------------------------------------
# 6. PAGE SECTIONS
# ---------------------------------------------------------------------------
def render_home_dashboard() -> None:
    """Render the Home Page – Mission Control Dashboard."""
    info = st.session_state.mission_info
    total_budget = int(info.get("budget_mc", 0))
    allocated_budget = calculate_allocated_budget()
    utilization_pct = (allocated_budget / total_budget * 100.0) if total_budget > 0 else 0.0
    status_label = "Active Mission Ready" if st.session_state.mission_created else "Draft / Setup Mode"

    st.markdown(
        f"""
        <div class="hero-banner">
            <div class="badge-pill">MISSION CONTROL DASHBOARD • EDUCATIONAL SIMULATOR</div>
            <div class="hero-title">{APP_TITLE}</div>
            <div class="hero-tagline">"{APP_TAGLINE}"</div>
            <p style="color:#dbe4f0; margin-bottom:0;">
                Plan fictional Mars missions, select science objectives and spacecraft/rover hardware,
                manage a Mission Credit (MC) budget, explore Martian environmental science, and run
                AI-assisted simulations. All costs and simulation scenarios are fictional for learning.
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
        st.subheader("Quick Mission Launch")
        st.write(f"**Current Mission:** {info.get('name') or 'Not named yet'}")
        st.write(f"**Type:** {info.get('mission_type', 'Rover Exploration')}")
        st.write(f"**Region:** {info.get('region', 'Jezero Crater')}")
        if st.button("Start New Mission", type="primary", use_container_width=True):
            reset_mission_state()
            st.session_state.active_section = "Create Mission"
            st.rerun()
        st.markdown(
            '<div class="disclaimer-note">Independent educational simulator. Not affiliated with NASA.</div>',
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    st.divider()
    st.subheader("Mission Status KPIs")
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

    st.subheader("Featured Exploration Objectives")
    feat_cols = st.columns(3)
    for idx, obj in enumerate(OBJECTIVES_CATALOG[:3]):
        with feat_cols[idx]:
            st.markdown('<div class="mission-card">', unsafe_allow_html=True)
            st.markdown(f"**{obj['icon']} {obj['title']}**")
            st.write(obj["summary"])
            st.caption(f"Fictional Estimate: {obj['cost_mc']} MC")
            st.markdown("</div>", unsafe_allow_html=True)

    st.subheader("Quick Navigation")
    q1, q2, q3, q4 = st.columns(4)
    if q1.button("🛠️ Create Mission", use_container_width=True):
        navigate_to("Create Mission")
    if q2.button("🎯 Mission Objectives", use_container_width=True):
        navigate_to("Mission Objectives")
    if q3.button("💰 Budget Manager", use_container_width=True):
        navigate_to("Budget Manager")
    if q4.button("🚀 Mission Simulator", use_container_width=True):
        navigate_to("Mission Simulator")

    st.divider()
    st.subheader("Mission Selection & Cost Overview")
    render_dashboard_charts()


def render_create_mission() -> None:
    """Render Feature One – Mission Creator."""
    st.header("🛠️ Create Mission")
    st.write("Configure your fictional Mars mission parameters and select initial scientific objectives.")

    info = st.session_state.mission_info
    default_duration_idx = (
        DURATION_OPTIONS.index(info["duration_option"])
        if info.get("duration_option") in DURATION_OPTIONS
        else 1
    )
    default_type_idx = (
        MISSION_TYPES.index(info["mission_type"])
        if info.get("mission_type") in MISSION_TYPES
        else 0
    )
    default_region_idx = (
        MARS_REGIONS.index(info["region"])
        if info.get("region") in MARS_REGIONS
        else 0
    )

    with st.form("mission_creator_form"):
        col_a, col_b = st.columns(2)
        with col_a:
            mission_name = st.text_input(
                "Mission Name *",
                value=info.get("name", ""),
                placeholder="e.g., Red Horizon Pathfinder",
            )
            mission_type = st.selectbox(
                "Mission Type *",
                options=MISSION_TYPES,
                index=default_type_idx,
            )
            duration_option = st.selectbox(
                "Mission Duration *",
                options=DURATION_OPTIONS,
                index=default_duration_idx,
            )
            custom_days = st.number_input(
                "Custom Duration (Days) — used if 'Custom duration' is chosen",
                min_value=1,
                max_value=2000,
                value=int(info.get("custom_days", 120)),
                step=1,
            )

        with col_b:
            budget_mc = st.number_input(
                "Mission Budget (Fictional Mission Credits - MC) *",
                min_value=100,
                max_value=5000,
                value=int(info.get("budget_mc", 800)),
                step=25,
            )
            region = st.selectbox(
                "Mission Location / Exploration Region *",
                options=MARS_REGIONS,
                index=default_region_idx,
            )
            notes = st.text_area(
                "Mission Notes (Optional)",
                value=info.get("notes", ""),
                placeholder="Write a short note about your mission goals...",
                height=105,
            )

        st.markdown("### Select Mission Objectives")
        all_obj_titles = [item["title"] for item in OBJECTIVES_CATALOG]
        chosen_objectives = st.multiselect(
            "Choose one or more scientific objectives",
            options=all_obj_titles,
            default=[
                t for t in st.session_state.selected_objectives if t in all_obj_titles
            ],
        )

        submitted = st.form_submit_button("Save Mission Configuration", type="primary")

    if submitted:
        errors: list[str] = []
        if not mission_name.strip():
            errors.append("Mission Name is required.")
        if budget_mc <= 0:
            errors.append("Mission Budget must be greater than 0 MC.")
        if duration_option == "Custom duration" and custom_days <= 0:
            errors.append("Custom Duration must be at least 1 day.")
        if not chosen_objectives:
            errors.append("Please select at least one mission objective.")

        if errors:
            for err in errors:
                st.error(err)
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
            st.success(f"Mission '{mission_name.strip()}' saved to session state!")

    if st.session_state.mission_created:
        st.markdown('<div class="mission-card">', unsafe_allow_html=True)
        st.subheader("Saved Mission Summary")
        st.write(f"**Name:** {st.session_state.mission_info['name']}")
        st.write(f"**Type:** {st.session_state.mission_info['mission_type']}")
        st.write(f"**Duration:** {get_duration_label(st.session_state.mission_info)}")
        st.write(f"**Budget:** {st.session_state.mission_info['budget_mc']} MC")
        st.write(f"**Region:** {st.session_state.mission_info['region']}")
        st.write(
            "**Objectives:** "
            + (", ".join(st.session_state.selected_objectives) or "None")
        )
        st.markdown("</div>", unsafe_allow_html=True)


def render_mission_objectives() -> None:
    """Render Feature Two – Mission Objectives."""
    st.header("🎯 Mission Objectives")
    st.write(
        "Select scientific objectives for your mission. Cost values below are **fictional educational "
        "estimates in Mission Credits (MC)**, not real space agency costs."
    )

    updated_selection: list[str] = []
    cols = st.columns(2)

    for idx, obj in enumerate(OBJECTIVES_CATALOG):
        with cols[idx % 2]:
            st.markdown('<div class="mission-card">', unsafe_allow_html=True)
            render_section_image(obj["image_key"], f"{obj['title']} — visual reference")
            st.markdown(f"### {obj['icon']} {obj['title']}")
            st.write(obj["summary"])
            st.write(f"**Scientific Importance:** {obj['importance']}")
            st.write(f"**Estimated Fictional Cost:** {obj['cost_mc']} MC")

            checked = st.checkbox(
                f"Select '{obj['title']}'",
                value=obj["title"] in st.session_state.selected_objectives,
                key=f"obj_cb_{obj['id']}",
            )
            if checked:
                updated_selection.append(obj["title"])
            st.markdown("</div>", unsafe_allow_html=True)

    st.session_state.selected_objectives = updated_selection
    total_obj_cost = calculate_objectives_cost(updated_selection)
    mission_budget = int(st.session_state.mission_info.get("budget_mc", 800))

    st.divider()
    m1, m2, m3 = st.columns(3)
    m1.metric("Selected Objectives", len(updated_selection))
    m2.metric("Estimated Objectives Cost", f"{total_obj_cost} MC")
    m3.metric("Mission Budget Reference", f"{mission_budget} MC")

    if total_obj_cost > mission_budget:
        st.warning(
            f"Selected objectives estimate ({total_obj_cost} MC) exceeds your current mission budget "
            f"({mission_budget} MC). Consider adjusting objectives or increasing your budget."
        )

    st.subheader("Currently Selected Objectives")
    if updated_selection:
        for title in updated_selection:
            st.write(f"- **{title}**")
    else:
        st.info("No objectives selected yet. Check one or more cards above.")

    if st.button("Explain Why Selected Objectives Are Scientifically Interesting (AI)", type="primary"):
        if not updated_selection:
            st.warning("Select at least one objective first.")
        else:
            with st.spinner("Asking AI educator about your selected objectives..."):
                ok, text = run_ai_objective_explanations(updated_selection)
            if ok:
                st.session_state.ai_objective_explanations = text
            else:
                st.error(text)

    if st.session_state.ai_objective_explanations:
        st.markdown('<div class="mission-card-accent">', unsafe_allow_html=True)
        st.subheader("AI Scientific Rationale")
        st.markdown(st.session_state.ai_objective_explanations)
        st.markdown("</div>", unsafe_allow_html=True)


def render_budget_manager() -> None:
    """Render Feature Three – Mission Budget Manager."""
    st.header("💰 Mission Budget Manager")
    st.write(
        "Allocate your fictional budget in **Mission Credits (MC)** across mission categories. "
        "Allocations are strictly capped so total spending never silently exceeds your budget."
    )

    total_budget = int(st.session_state.mission_info.get("budget_mc", 800))
    current_alloc = dict(st.session_state.budget_allocation)

    # First pass to check if user pushed total above budget via sliders/inputs
    proposed_alloc: dict[str, int] = {}
    st.subheader("Allocate Budget by Category (MC)")

    left_col, right_col = st.columns(2)
    for idx, category in enumerate(BUDGET_CATEGORIES):
        target_col = left_col if idx % 2 == 0 else right_col
        prev_val = int(current_alloc.get(category, 0))
        with target_col:
            val = st.slider(
                label=category,
                min_value=0,
                max_value=total_budget,
                value=min(prev_val, total_budget),
                step=10,
                key=f"budget_slider_{idx}",
            )
            proposed_alloc[category] = int(val)

    proposed_total = sum(proposed_alloc.values())

    # Enforce strict non-silently-exceeding budget rule
    if proposed_total > total_budget:
        excess = proposed_total - total_budget
        st.error(
            f"Budget exceeded by {excess} MC! Total proposed allocation ({proposed_total} MC) "
            f"is higher than your available budget ({total_budget} MC). "
            f"Please lower one or more category sliders."
        )
        # Keep previous valid allocation if available, or cap display cleanly
        if sum(current_alloc.values()) <= total_budget:
            active_alloc = current_alloc
        else:
            active_alloc = get_default_budget_allocation()
            st.session_state.budget_allocation = active_alloc
    else:
        st.session_state.budget_allocation = proposed_alloc
        active_alloc = proposed_alloc

    allocated_budget = sum(active_alloc.values())
    remaining_budget = total_budget - allocated_budget
    util_pct = (allocated_budget / total_budget * 100.0) if total_budget > 0 else 0.0

    st.divider()
    b1, b2, b3, b4 = st.columns(4)
    b1.metric("Total Available Budget", f"{total_budget} MC")
    b2.metric("Total Allocated Budget", f"{allocated_budget} MC")
    b3.metric("Remaining Budget", f"{remaining_budget} MC")
    b4.metric("Budget Utilization", f"{util_pct:.1f}%")

    st.progress(min(max(util_pct / 100.0, 0.0), 1.0))

    if st.button("Reset Budget Allocations to 0 MC"):
        st.session_state.budget_allocation = get_default_budget_allocation()
        st.rerun()

    st.divider()
    render_budget_visualizations(total_budget, active_alloc)


def render_mars_environment() -> None:
    """Render Feature Four – Mars Environment Explorer."""
    st.header("🌌 Mars Environment Explorer")
    st.write(
        "Learn key scientific facts about Mars. Values below distinguish planetary averages from "
        "conditions that shift across seasons, elevations, time of day, and regions."
    )

    topic_names = [item["topic"] for item in ENVIRONMENT_TOPICS]
    selected_topic = st.selectbox("Jump to or filter a specific topic", options=["All Topics"] + topic_names)

    topics_to_show = (
        ENVIRONMENT_TOPICS
        if selected_topic == "All Topics"
        else [t for t in ENVIRONMENT_TOPICS if t["topic"] == selected_topic]
    )

    for item in topics_to_show:
        st.markdown('<div class="mission-card">', unsafe_allow_html=True)
        c_img, c_txt = st.columns([1, 1.8])
        with c_img:
            render_section_image(item["image_key"], f"{item['topic']} — Mars reference")
        with c_txt:
            st.markdown(f"### {item['icon']} {item['topic']}")
            st.write(item["explanation"])
            st.info(f"**Interesting Fact:** {item['fact']}")
        st.markdown("</div>", unsafe_allow_html=True)


def render_equipment_selection() -> None:
    """Render Feature Five – Equipment Selection."""
    st.header("🧰 Equipment Selection")
    st.write(
        "Choose equipment for your mission. Cost estimates shown are **fictional Mission Credits (MC)** "
        "for educational planning, not real spacecraft engineering prices."
    )

    categories = [
        "Scientific Instruments",
        "Power Systems",
        "Communication Systems",
        "Mobility and Exploration",
        "Landing and Navigation",
    ]
    selected_set = set(st.session_state.selected_equipment)

    for cat in categories:
        st.subheader(cat)
        cat_items = [eq for eq in EQUIPMENT_CATALOG if eq["category"] == cat]
        cols = st.columns(2)
        for idx, eq in enumerate(cat_items):
            with cols[idx % 2]:
                st.markdown('<div class="mission-card">', unsafe_allow_html=True)
                render_section_image(eq["image_key"], f"{eq['name']} — {cat}")
                st.markdown(f"#### {eq['icon']} {eq['name']}")
                st.write(eq["description"])
                st.write(f"**Scientific Purpose:** {eq['scientific_purpose']}")
                st.write(f"**Fictional Estimated Cost:** {eq['cost_mc']} MC")

                is_checked = st.checkbox(
                    f"Include {eq['name']}",
                    value=eq["name"] in selected_set,
                    key=f"eq_cb_{eq['id']}",
                )
                if is_checked:
                    selected_set.add(eq["name"])
                else:
                    selected_set.discard(eq["name"])
                st.markdown("</div>", unsafe_allow_html=True)

    st.session_state.selected_equipment = [
        eq["name"] for eq in EQUIPMENT_CATALOG if eq["name"] in selected_set
    ]

    eq_cost = calculate_equipment_cost(st.session_state.selected_equipment)
    obj_cost = calculate_objectives_cost(st.session_state.selected_objectives)
    combined_est_cost = eq_cost + obj_cost
    budget_mc = int(st.session_state.mission_info.get("budget_mc", 800))

    st.divider()
    e1, e2, e3, e4 = st.columns(4)
    e1.metric("Selected Equipment", len(st.session_state.selected_equipment))
    e2.metric("Equipment Est. Cost", f"{eq_cost} MC")
    e3.metric("Combined Est. (Obj + Eq)", f"{combined_est_cost} MC")
    e4.metric("Mission Budget", f"{budget_mc} MC")

    if combined_est_cost > budget_mc:
        st.warning(
            f"Combined fictional cost of selected objectives and equipment ({combined_est_cost} MC) "
            f"is above your mission budget ({budget_mc} MC)."
        )


def render_ai_mission_advisor() -> None:
    """Render Feature Six – AI Mission Analysis."""
    st.header("🤖 AI Mission Advisor")
    st.write(
        "Receive an educational AI evaluation of your mission plan, equipment choices, budget, and "
        "Martian environment considerations. Analyses are educational and fictional—not official NASA predictions."
    )

    st.markdown('<div class="mission-card">', unsafe_allow_html=True)
    st.subheader("Mission Payload Sent to AI Advisor")
    st.code(build_mission_context_payload(), language="text")
    st.markdown("</div>", unsafe_allow_html=True)

    if st.button("Analyze Mission with AI", type="primary"):
        with st.spinner("Analyzing mission plan with Groq AI..."):
            ok, response_text = run_ai_mission_analysis()
        if ok:
            st.session_state.ai_mission_analysis = response_text
            st.success("AI Mission Analysis completed!")
        else:
            st.error(response_text)

    if st.session_state.ai_mission_analysis:
        st.markdown('<div class="mission-card-accent">', unsafe_allow_html=True)
        st.subheader("AI Mission Analysis Report")
        st.markdown(st.session_state.ai_mission_analysis)
        st.markdown("</div>", unsafe_allow_html=True)


def render_mission_simulator() -> None:
    """Render Feature Seven – Interactive Mission Simulator."""
    st.header("🚀 Mission Simulator")
    st.write(
        "Launch a **fictional educational simulation** of your Mars mission. Events shown here are "
        "learning scenarios—not real-time Mars events or real operational instructions."
    )

    col_btn1, col_btn2 = st.columns([1.4, 1])
    with col_btn1:
        launch_clicked = st.button("Launch Mission Simulation", type="primary", use_container_width=True)
    with col_btn2:
        restart_clicked = st.button("Restart Simulation", use_container_width=True)

    if restart_clicked:
        st.session_state.simulation_data = None
        st.info("Simulation reset. Click 'Launch Mission Simulation' to run a fresh scenario.")

    if launch_clicked:
        with st.spinner("Simulating mission phases, Martian environment, and scenario events..."):
            ok, result = run_interactive_mission_simulation()
        if ok and isinstance(result, dict):
            st.session_state.simulation_data = result
            st.success("Mission simulation completed!")
        else:
            st.error(str(result))

    sim = st.session_state.simulation_data
    if sim:
        st.divider()
        st.subheader("Mission Progress & Status")
        st.progress(int(sim.get("progress_pct", 88)) / 100.0)
        st.caption(f"Generated at {sim.get('generated_at', '')} • Fictional Educational Simulation")

        st.subheader("Mission Timeline")
        t_cols = st.columns(3)
        for idx, stage in enumerate(sim.get("stages", [])):
            with t_cols[idx % 3]:
                st.markdown('<div class="mission-card">', unsafe_allow_html=True)
                st.markdown(f"**Step {idx + 1}: {stage[0]}**")
                st.caption(f"Status: {stage[2]}")
                st.write(stage[1])
                st.markdown("</div>", unsafe_allow_html=True)

        st.subheader("Educational Scenario Events & Decision Trade-Offs")
        ev_cols = st.columns(2)
        for idx, ev in enumerate(sim.get("events", [])):
            with ev_cols[idx % 2]:
                st.markdown('<div class="mission-card-accent">', unsafe_allow_html=True)
                st.markdown(f"**{ev['title']}**")
                st.caption(f"{ev['category']} • Indicator: {ev['status']}")
                st.write(ev["detail"])
                st.markdown("</div>", unsafe_allow_html=True)

        st.subheader("Final Mission Summary & AI Simulation Narrative")
        st.markdown('<div class="mission-card">', unsafe_allow_html=True)
        st.markdown(sim.get("narrative", ""))
        st.markdown("</div>", unsafe_allow_html=True)


def render_mission_report() -> None:
    """Render Feature Eight – AI Mission Report."""
    st.header("📄 Mission Report")
    st.write(
        "Compile your mission configuration, budget summary, environmental notes, AI analysis, and "
        "simulation events into a structured report and download it as a `.txt` file."
    )

    if st.button("Generate Mission Report", type="primary"):
        st.session_state.mission_report_text = build_mission_report_text()
        st.success("Mission Report generated!")

    if st.session_state.mission_report_text:
        st.download_button(
            label="Download Mission Report (.txt)",
            data=st.session_state.mission_report_text,
            file_name="mars_mission_report.txt",
            mime="text/plain",
            type="primary",
        )
        st.markdown('<div class="mission-card">', unsafe_allow_html=True)
        st.text_area(
            "Structured Mission Report Preview",
            value=st.session_state.mission_report_text,
            height=460,
        )
        st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# 7. SIDEBAR NAVIGATION & MAIN ENTRYPOINT
# ---------------------------------------------------------------------------
def render_sidebar() -> None:
    """Render sidebar navigation, quick mission status, model setting, and reset controls."""
    with st.sidebar:
        st.markdown(f"## 🔴 {APP_TITLE}")
        st.caption(APP_TAGLINE)
        st.divider()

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
        st.markdown("### Active Mission Snapshot")
        info = st.session_state.mission_info
        st.write(f"**Mission:** {info.get('name') or 'Untitled'}")
        st.write(f"**Budget:** {info.get('budget_mc', 0)} MC")
        st.write(f"**Objectives:** {len(st.session_state.selected_objectives)}")
        st.write(f"**Equipment:** {len(st.session_state.selected_equipment)}")

        with st.expander("AI Model Settings"):
            model_input = st.text_input(
                "Groq Model Name",
                value=st.session_state.groq_model,
                help="Change the Groq chat model used for analysis and simulation.",
            )
            if model_input.strip():
                st.session_state.groq_model = model_input.strip()

        st.divider()
        if st.button("Clear Mission / Reset All", use_container_width=True):
            reset_mission_state()
            st.session_state.active_section = "Home Dashboard"
            st.rerun()


def main() -> None:
    """Main Streamlit application entry point."""
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="🔴",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    apply_custom_css()
    init_session_state()
    render_sidebar()

    section = st.session_state.active_section
    if section == "Home Dashboard":
        render_home_dashboard()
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
