"""
Configuration for Daily Images App
Defines image categories, API sources, and settings.
"""

import os

# Output directory for generated HTML reports
OUTPUT_DIR = "output"

# Image processing settings
MAX_IMAGE_WIDTH = 600   # pixels — resize images to this max width
JPEG_QUALITY = 80       # JPEG compression quality (1–100)
REQUEST_TIMEOUT = 15    # seconds — timeout for API calls and image downloads

# ─────────────────────────────────────────────────────────────
#  EMAIL CONFIGURATION
# ─────────────────────────────────────────────────────────────

DEFAULT_SENDER = "your-sender@gmail.com"
DEFAULT_RECIPIENTS = [
    "recipient1@example.com",
    "recipient2@example.com",
    "recipient3@example.com",
]

# ─────────────────────────────────────────────────────────────
#  API KEYS — loaded from environment variables
#  APIs without keys set will be skipped gracefully
# ─────────────────────────────────────────────────────────────

def get_api_keys():
    """Load API keys from environment variables."""
    return {
        "unsplash": os.getenv("UNSPLASH_ACCESS_KEY", ""),
        "pexels": os.getenv("PEXELS_API_KEY", ""),
        "pixabay": os.getenv("PIXABAY_API_KEY", ""),
        "nasa": os.getenv("NASA_API_KEY", "DEMO_KEY"),
        "europeana": os.getenv("EUROPEANA_API_KEY", ""),
    }

# ─────────────────────────────────────────────────────────────
#  IMAGE CATEGORIES
#  Each category becomes a section in the email.
#  Each source entry defines which API to call and what query.
#  During testing, all sources are active (1 image per source).
#  Remove underperforming sources later.
# ─────────────────────────────────────────────────────────────

IMAGE_CATEGORIES = [
    # ── 1. Landmarks ──────────────────────────────────────────
    {
        "name": "🏛️ Landmarks & Famous Buildings",
        "sources": [
            {"api": "unsplash", "query": "famous landmark architecture world heritage"},
            {"api": "pexels", "query": "famous landmark building"},
            {"api": "pixabay", "query": "famous landmark monument"},
            {"api": "wikimedia", "query": "World Heritage Site landmark"},
        ],
    },
    # ── 2. NASA ───────────────────────────────────────────────
    {
        "name": "🚀 NASA Astronomy & Space",
        "sources": [
            {"api": "nasa_apod"},
            {"api": "nasa_image_library", "query": "nebula galaxy deep space"},
            {"api": "nasa_epic"},
        ],
    },
    # ── 3. IT Infrastructure ──────────────────────────────────
    {
        "name": "💻 IT Infrastructure",
        "sources": [
            {"api": "unsplash", "query": "server room data center"},
            {"api": "pexels", "query": "data center network infrastructure"},
            {"api": "pixabay", "query": "server room technology"},
        ],
    },
    # ── 4a. Ecosystems ────────────────────────────────────────
    {
        "name": "🌲 Ecosystems — Forests, Plants & Trees",
        "sources": [
            {"api": "unsplash", "query": "forest rainforest ecosystem"},
            {"api": "pexels", "query": "forest trees plants nature"},
            {"api": "pixabay", "query": "forest ecosystem trees"},
            {"api": "inaturalist", "query": "forest", "taxon_id": 47126},
            {"api": "gbif", "taxon_key": 6},
        ],
    },
    # ── 4b. Mammals ───────────────────────────────────────────
    {
        "name": "🦁 Mammals",
        "sources": [
            {"api": "unsplash", "query": "wildlife mammal animal"},
            {"api": "pexels", "query": "wildlife mammal safari"},
            {"api": "inaturalist", "taxon_id": 40151},
            {"api": "gbif", "taxon_key": 359},
        ],
    },
    # ── 4c. Fish ──────────────────────────────────────────────
    {
        "name": "🐟 Fish & Marine Life",
        "sources": [
            {"api": "unsplash", "query": "fish underwater marine life"},
            {"api": "inaturalist", "taxon_id": 47178},
            {"api": "gbif", "taxon_key": 587},
        ],
    },
    # ── 4d. Insects ───────────────────────────────────────────
    {
        "name": "🦋 Insects",
        "sources": [
            {"api": "unsplash", "query": "insect butterfly beetle macro"},
            {"api": "inaturalist", "taxon_id": 47158},
            {"api": "gbif", "taxon_key": 216},
        ],
    },
    # ── 4e. Birds ─────────────────────────────────────────────
    {
        "name": "🦅 Birds",
        "sources": [
            {"api": "unsplash", "query": "bird wildlife eagle parrot"},
            {"api": "inaturalist", "taxon_id": 3},
            {"api": "gbif", "taxon_key": 212},
        ],
    },
    # ── 4f. Reptiles & Amphibians ─────────────────────────────
    {
        "name": "🦎 Reptiles, Lizards & Amphibians",
        "sources": [
            {"api": "unsplash", "query": "reptile lizard frog snake"},
            {"api": "inaturalist", "taxon_id": 26036},
            {"api": "gbif", "taxon_key": 11592253},
        ],
    },
    # ── 4g. Fungi ─────────────────────────────────────────────
    {
        "name": "🍄 Fungi & Mushrooms",
        "sources": [
            {"api": "unsplash", "query": "mushroom fungi forest floor"},
            {"api": "inaturalist", "taxon_id": 47170},
            {"api": "gbif", "taxon_key": 5},
        ],
    },
    # ── 4h. Humans ────────────────────────────────────────────
    {
        "name": "👤 Humans & Culture",
        "sources": [
            {"api": "unsplash", "query": "people culture portrait world"},
            {"api": "pexels", "query": "people culture diverse portrait"},
            {"api": "pixabay", "query": "people culture portrait"},
        ],
    },
    # ── 4i. Macro ─────────────────────────────────────────────
    {
        "name": "🔬 Macro Photography",
        "sources": [
            {"api": "unsplash", "query": "macro photography close-up detail"},
            {"api": "pexels", "query": "macro close-up photography"},
            {"api": "pixabay", "query": "macro close-up photography"},
        ],
    },
    # ── 5. Underwater / Ocean ─────────────────────────────────
    {
        "name": "🌊 Underwater & Ocean Worlds",
        "sources": [
            {"api": "unsplash", "query": "coral reef underwater ocean deep sea"},
            {"api": "pexels", "query": "underwater ocean coral reef"},
            {"api": "inaturalist", "query": "marine coral reef", "taxon_id": 48222},
        ],
    },
    # ── 6. Weather Phenomena ──────────────────────────────────
    {
        "name": "⛈️ Weather Phenomena",
        "sources": [
            {"api": "unsplash", "query": "aurora borealis lightning storm rainbow"},
            {"api": "pexels", "query": "lightning storm aurora weather"},
        ],
    },
    # ── 7. Historical / Vintage ───────────────────────────────
    {
        "name": "📜 Historical & Vintage Photos",
        "sources": [
            {"api": "library_of_congress", "query": "historical photograph vintage"},
            {"api": "europeana", "query": "vintage photograph"},
        ],
    },
    # ── 8. Art & Museum Masterpieces ──────────────────────────
    {
        "name": "🎨 Art & Museum Masterpieces",
        "sources": [
            {"api": "met_museum", "query": "painting"},
            {"api": "art_institute", "query": "painting masterpiece"},
            {"api": "rijksmuseum", "query": "painting"},
        ],
    },
    # ── 9. Geology & Earth Formations ─────────────────────────
    {
        "name": "🌋 Geology & Earth Formations",
        "sources": [
            {"api": "unsplash", "query": "geology volcanic formation"},
            {"api": "pexels", "query": "volcano canyon geological formation"},
            {"api": "wikimedia", "query": "geological formation volcano canyon"},
        ],
    },
]
