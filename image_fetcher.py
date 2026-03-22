"""
Image Fetcher for Daily Images App
Fetches images from multiple free APIs, downloads, resizes, and compresses them.

Each API handler returns a standardised result dict or None on failure.
Missing API keys are handled gracefully — those sources are skipped.
"""

import io
import time
import random
import base64
import requests
from PIL import Image
from config import MAX_IMAGE_WIDTH, JPEG_QUALITY, REQUEST_TIMEOUT


# ─────────────────────────────────────────────────────────────
#  IMAGE PROCESSING
# ─────────────────────────────────────────────────────────────

def _download_and_process(url, timeout=REQUEST_TIMEOUT, headers=None):
    """
    Download an image from URL, resize to max width, compress as JPEG.
    Returns Base64-encoded JPEG string or None on failure.
    """
    try:
        req_headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        if headers:
            req_headers.update(headers)
        resp = requests.get(url, timeout=timeout, stream=True,
                            headers=req_headers)
        resp.raise_for_status()

        img = Image.open(io.BytesIO(resp.content))

        # Convert to RGB (handles RGBA, P, L modes)
        if img.mode not in ("RGB",):
            img = img.convert("RGB")

        # Resize if wider than max
        if img.width > MAX_IMAGE_WIDTH:
            ratio = MAX_IMAGE_WIDTH / img.width
            new_size = (MAX_IMAGE_WIDTH, int(img.height * ratio))
            img = img.resize(new_size, Image.LANCZOS)

        # Compress to JPEG
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=JPEG_QUALITY, optimize=True)
        return base64.b64encode(buf.getvalue()).decode("utf-8")

    except Exception as e:
        print(f"      Download/process failed: {e}")
        return None


def _make_result(title, description, image_b64, source_name, source_url=""):
    """Build a standardised image result dict."""
    return {
        "title": title or "Untitled",
        "description": description or "",
        "image_b64": image_b64,
        "source_name": source_name,
        "source_url": source_url,
        "error": None,
    }


# ─────────────────────────────────────────────────────────────
#  API HANDLERS — each returns a result dict or None
# ─────────────────────────────────────────────────────────────

def _fetch_unsplash(query, api_key):
    """Fetch a random image from Unsplash matching query."""
    if not api_key:
        return None

    try:
        resp = requests.get(
            "https://api.unsplash.com/photos/random",
            params={"query": query, "orientation": "landscape"},
            headers={"Authorization": f"Client-ID {api_key}"},
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()

        title = data.get("alt_description") or data.get("description") or query.title()
        description = data.get("description") or data.get("alt_description") or ""
        if description == title:
            description = f"Photo by {data.get('user', {}).get('name', 'Unknown')} on Unsplash"
        image_url = data.get("urls", {}).get("regular", "")

        if not image_url:
            return None

        image_b64 = _download_and_process(image_url)
        if not image_b64:
            return None

        return _make_result(
            title=title.capitalize() if title else query.title(),
            description=description,
            image_b64=image_b64,
            source_name="Unsplash",
            source_url=data.get("links", {}).get("html", "https://unsplash.com"),
        )
    except Exception as e:
        print(f"      Unsplash error: {e}")
        return None


def _fetch_pexels(query, api_key):
    """Fetch a random image from Pexels matching query."""
    if not api_key:
        return None

    try:
        page = random.randint(1, 5)
        resp = requests.get(
            "https://api.pexels.com/v1/search",
            params={"query": query, "per_page": 15, "page": page, "orientation": "landscape"},
            headers={"Authorization": api_key},
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()

        photos = data.get("photos", [])
        if not photos:
            return None

        photo = random.choice(photos)
        title = photo.get("alt") or query.title()
        photographer = photo.get("photographer", "Unknown")
        description = f"Photo by {photographer} on Pexels"
        image_url = photo.get("src", {}).get("large", "")

        if not image_url:
            return None

        image_b64 = _download_and_process(image_url)
        if not image_b64:
            return None

        return _make_result(
            title=title,
            description=description,
            image_b64=image_b64,
            source_name="Pexels",
            source_url=photo.get("url", "https://pexels.com"),
        )
    except Exception as e:
        print(f"      Pexels error: {e}")
        return None


def _fetch_pixabay(query, api_key):
    """Fetch a random image from Pixabay matching query."""
    if not api_key:
        return None

    try:
        page = random.randint(1, 5)
        resp = requests.get(
            "https://pixabay.com/api/",
            params={
                "key": api_key, "q": query, "image_type": "photo",
                "per_page": 20, "page": page, "orientation": "horizontal",
                "safesearch": "true",
            },
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()

        hits = data.get("hits", [])
        if not hits:
            return None

        hit = random.choice(hits)
        title = hit.get("tags", query).title()
        description = f"Photo by {hit.get('user', 'Unknown')} on Pixabay"
        image_url = hit.get("webformatURL", "")

        if not image_url:
            return None

        image_b64 = _download_and_process(image_url)
        if not image_b64:
            return None

        return _make_result(
            title=title,
            description=description,
            image_b64=image_b64,
            source_name="Pixabay",
            source_url=hit.get("pageURL", "https://pixabay.com"),
        )
    except Exception as e:
        print(f"      Pixabay error: {e}")
        return None


def _fetch_nasa_apod(api_key):
    """Fetch NASA Astronomy Picture of the Day."""
    try:
        resp = requests.get(
            "https://api.nasa.gov/planetary/apod",
            params={"api_key": api_key},
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()

        # APOD can be a video — skip if not image
        if data.get("media_type") != "image":
            return None

        title = data.get("title", "Astronomy Picture of the Day")
        description = data.get("explanation", "")
        # Truncate long descriptions
        if len(description) > 300:
            description = description[:297] + "..."
        image_url = data.get("url", "")

        if not image_url:
            return None

        image_b64 = _download_and_process(image_url)
        if not image_b64:
            return None

        return _make_result(
            title=title,
            description=description,
            image_b64=image_b64,
            source_name="NASA APOD",
            source_url="https://apod.nasa.gov/apod/astropix.html",
        )
    except Exception as e:
        print(f"      NASA APOD error: {e}")
        return None


def _fetch_nasa_image_library(query):
    """Fetch a random image from NASA's Image and Video Library (no key required)."""
    try:
        # Try a random page first, fall back to page 1 if empty
        for page in [random.randint(1, 5), 1]:
            resp = requests.get(
                "https://images-api.nasa.gov/search",
                params={"q": query, "media_type": "image", "page": page, "page_size": 10},
                timeout=REQUEST_TIMEOUT,
            )
            resp.raise_for_status()
            data = resp.json()

            items = data.get("collection", {}).get("items", [])
            if items:
                break

        if not items:
            return None

        item = random.choice(items)
        item_data = item.get("data", [{}])[0]
        title = item_data.get("title", query.title())
        description = item_data.get("description", "")
        if len(description) > 300:
            description = description[:297] + "..."

        links = item.get("links", [])
        image_url = links[0].get("href", "") if links else ""

        if not image_url:
            return None

        image_b64 = _download_and_process(image_url)
        if not image_b64:
            return None

        return _make_result(
            title=title,
            description=description,
            image_b64=image_b64,
            source_name="NASA Image Library",
            source_url="https://images.nasa.gov/",
        )
    except Exception as e:
        print(f"      NASA Image Library error: {e}")
        return None


def _fetch_nasa_epic(api_key):
    """Fetch the latest Earth image from NASA EPIC (DSCOVR satellite)."""
    try:
        # Try natural (most recent), fall back to enhanced if service is down
        data = None
        for collection in ["natural", "enhanced"]:
            try:
                resp = requests.get(
                    f"https://api.nasa.gov/EPIC/api/{collection}",
                    params={"api_key": api_key},
                    timeout=REQUEST_TIMEOUT,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    if data:
                        break
            except requests.exceptions.Timeout:
                continue

        if not data:
            return None

        # Remember which collection worked
        active_collection = collection

        # Pick a random recent image
        entry = random.choice(data[:5]) if len(data) >= 5 else data[0]
        caption = entry.get("caption", "Earth from DSCOVR satellite")
        image_name = entry.get("image", "")
        date_str = entry.get("date", "")

        if not image_name or not date_str:
            return None

        # Parse date for URL construction
        date_part = date_str.split(" ")[0]  # "2024-01-15"
        year, month, day = date_part.split("-")

        image_url = (
            f"https://api.nasa.gov/EPIC/archive/{active_collection}/"
            f"{year}/{month}/{day}/png/{image_name}.png"
            f"?api_key={api_key}"
        )

        image_b64 = _download_and_process(image_url, timeout=30)
        if not image_b64:
            return None

        return _make_result(
            title="Earth from Space (DSCOVR EPIC)",
            description=caption if len(caption) <= 300 else caption[:297] + "...",
            image_b64=image_b64,
            source_name="NASA EPIC",
            source_url="https://epic.gsfc.nasa.gov/",
        )
    except Exception as e:
        print(f"      NASA EPIC error: {e}")
        return None


def _fetch_inaturalist(taxon_id, query=""):
    """Fetch a random research-grade observation photo from iNaturalist."""
    try:
        page = random.randint(1, 20)
        params = {
            "photos": "true",
            "quality_grade": "research",
            "per_page": 5,
            "page": page,
            "order": "desc",
            "order_by": "votes",
        }
        if taxon_id:
            params["taxon_id"] = taxon_id
        if query:
            params["q"] = query

        resp = requests.get(
            "https://api.inaturalist.org/v1/observations",
            params=params,
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": "DailyImagesApp/1.0"},
        )
        resp.raise_for_status()
        data = resp.json()

        results = data.get("results", [])
        if not results:
            return None

        obs = random.choice(results)
        taxon = obs.get("taxon", {})
        common_name = taxon.get("preferred_common_name", "")
        scientific_name = taxon.get("name", "")
        title = common_name or scientific_name or "Nature Observation"
        description = f"{scientific_name}" if common_name else ""
        if obs.get("place_guess"):
            description += f" — {obs['place_guess']}" if description else obs["place_guess"]

        photos = obs.get("photos", [])
        if not photos:
            return None

        # Replace 'square' with 'medium' for better resolution
        image_url = photos[0].get("url", "").replace("square", "medium")
        if not image_url:
            return None

        image_b64 = _download_and_process(image_url)
        if not image_b64:
            return None

        return _make_result(
            title=title,
            description=description,
            image_b64=image_b64,
            source_name="iNaturalist",
            source_url=f"https://www.inaturalist.org/observations/{obs.get('id', '')}",
        )
    except Exception as e:
        print(f"      iNaturalist error: {e}")
        return None


def _fetch_gbif(taxon_key):
    """Fetch a random occurrence photo from GBIF (Global Biodiversity Information Facility)."""
    try:
        # Random offset for variety (GBIF has millions per taxon)
        offset = random.randint(0, 500)

        resp = requests.get(
            "https://api.gbif.org/v1/occurrence/search",
            params={
                "taxonKey": taxon_key,
                "mediaType": "StillImage",
                "limit": 10,
                "offset": offset,
                "hasCoordinate": "true",
            },
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": "DailyImagesApp/1.0"},
        )
        resp.raise_for_status()
        data = resp.json()

        results = data.get("results", [])
        if not results:
            return None

        # Pick a random result that has media
        random.shuffle(results)
        for occ in results:
            media = occ.get("media", [])
            if not media:
                continue

            image_url = media[0].get("identifier", "")
            if not image_url or not image_url.startswith("http"):
                continue

            species = occ.get("species", "")
            generic = occ.get("genericName", "")
            common = occ.get("vernacularName", "")
            title = common or species or generic or "Wildlife Observation"
            description = species if common else ""
            country = occ.get("country", "")
            if country:
                description += f" — {country}" if description else country

            image_b64 = _download_and_process(image_url)
            if not image_b64:
                continue

            return _make_result(
                title=title,
                description=description,
                image_b64=image_b64,
                source_name="GBIF",
                source_url=f"https://www.gbif.org/occurrence/{occ.get('key', '')}",
            )

        return None

    except Exception as e:
        print(f"      GBIF error: {e}")
        return None


def _fetch_wikimedia(query):
    """Fetch a random image from Wikimedia Commons (no key required)."""
    try:
        resp = requests.get(
            "https://commons.wikimedia.org/w/api.php",
            params={
                "action": "query",
                "generator": "search",
                "gsrnamespace": 6,  # File namespace
                "gsrsearch": query,
                "gsrlimit": 10,
                "prop": "imageinfo",
                "iiprop": "url|extmetadata",
                "iiurlwidth": MAX_IMAGE_WIDTH,
                "format": "json",
            },
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": "DailyImagesApp/1.0 (https://github.com)"},
        )
        resp.raise_for_status()
        data = resp.json()

        pages = data.get("query", {}).get("pages", {})
        if not pages:
            return None

        page = random.choice(list(pages.values()))
        imageinfo = page.get("imageinfo", [{}])[0]
        image_url = imageinfo.get("thumburl") or imageinfo.get("url", "")

        if not image_url:
            return None

        # Extract metadata
        meta = imageinfo.get("extmetadata", {})
        title = meta.get("ObjectName", {}).get("value", page.get("title", query.title()))
        # Clean up title — remove "File:" prefix
        if title.startswith("File:"):
            title = title[5:]
        # Remove file extensions from title
        for ext in [".jpg", ".jpeg", ".png", ".gif", ".svg", ".tif", ".tiff"]:
            if title.lower().endswith(ext):
                title = title[:-len(ext)]
        title = title.replace("_", " ").strip()

        description_raw = meta.get("ImageDescription", {}).get("value", "")
        # Strip HTML tags from description
        import re
        description = re.sub(r"<[^>]+>", "", description_raw).strip()
        if len(description) > 300:
            description = description[:297] + "..."

        image_b64 = _download_and_process(image_url)
        if not image_b64:
            return None

        return _make_result(
            title=title or query.title(),
            description=description or "Image from Wikimedia Commons",
            image_b64=image_b64,
            source_name="Wikimedia Commons",
            source_url=imageinfo.get("descriptionurl", "https://commons.wikimedia.org"),
        )
    except Exception as e:
        print(f"      Wikimedia error: {e}")
        return None



def _fetch_met_museum(query):
    """Fetch a random artwork from The Metropolitan Museum of Art (no key required)."""
    try:
        # Step 1: Search for object IDs
        resp = requests.get(
            "https://collectionapi.metmuseum.org/public/collection/v1/search",
            params={"q": query, "hasImages": True, "isHighlight": True},
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()

        object_ids = data.get("objectIDs", [])
        if not object_ids:
            # Retry without isHighlight
            resp = requests.get(
                "https://collectionapi.metmuseum.org/public/collection/v1/search",
                params={"q": query, "hasImages": True},
                timeout=REQUEST_TIMEOUT,
            )
            resp.raise_for_status()
            data = resp.json()
            object_ids = data.get("objectIDs", [])

        if not object_ids:
            return None

        # Step 2: Pick a random object and get details
        # Try up to 3 objects in case some lack images
        random.shuffle(object_ids)
        for obj_id in object_ids[:3]:
            try:
                resp2 = requests.get(
                    f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{obj_id}",
                    timeout=REQUEST_TIMEOUT,
                )
                resp2.raise_for_status()
                obj = resp2.json()

                image_url = obj.get("primaryImage", "")
                if not image_url:
                    continue

                title = obj.get("title", "Untitled Artwork")
                artist = obj.get("artistDisplayName", "Unknown Artist")
                date = obj.get("objectDate", "")
                medium = obj.get("medium", "")

                description_parts = [artist]
                if date:
                    description_parts.append(date)
                if medium:
                    description_parts.append(medium)
                description = " — ".join(description_parts)

                image_b64 = _download_and_process(image_url)
                if not image_b64:
                    continue

                return _make_result(
                    title=title,
                    description=description,
                    image_b64=image_b64,
                    source_name="The Met Museum",
                    source_url=obj.get("objectURL", "https://www.metmuseum.org"),
                )
            except Exception:
                continue

        return None
    except Exception as e:
        print(f"      Met Museum error: {e}")
        return None


def _fetch_art_institute(query):
    """Fetch a random artwork from the Art Institute of Chicago (no key required)."""
    try:
        page = random.randint(1, 5)
        resp = requests.get(
            "https://api.artic.edu/api/v1/artworks/search",
            params={
                "q": query,
                "fields": "id,title,artist_display,date_display,image_id,thumbnail",
                "limit": 10,
                "page": page,
            },
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()

        artworks = data.get("data", [])
        # Filter to those with images
        artworks = [a for a in artworks if a.get("image_id")]
        if not artworks:
            return None

        art = random.choice(artworks)
        title = art.get("title", "Untitled Artwork")
        artist = art.get("artist_display", "Unknown Artist")
        date = art.get("date_display", "")
        description = f"{artist}" + (f" — {date}" if date else "")

        image_id = art["image_id"]
        image_url = f"https://www.artic.edu/iiif/2/{image_id}/full/600,/0/default.jpg"

        image_b64 = _download_and_process(image_url, headers={
            "Referer": "https://www.artic.edu/",
            "Accept": "image/webp,image/apng,image/*,*/*;q=0.8",
        })
        if not image_b64:
            return None

        return _make_result(
            title=title,
            description=description,
            image_b64=image_b64,
            source_name="Art Institute of Chicago",
            source_url=f"https://www.artic.edu/artworks/{art['id']}",
        )
    except Exception as e:
        print(f"      Art Institute error: {e}")
        return None


def _fetch_rijksmuseum(query):
    """Fetch a random artwork from the Rijksmuseum (free API, no key needed)."""
    try:
        # Step 1: Search the new Linked Art API
        resp = requests.get(
            "https://data.rijksmuseum.nl/search/collection",
            params={"type": "painting", "description": query, "imageAvailable": "true"},
            timeout=REQUEST_TIMEOUT,
            headers={"Accept": "application/json"},
        )
        resp.raise_for_status()
        items = resp.json().get("orderedItems", [])
        if not items:
            return None

        # Pick a random item
        item = random.choice(items[:20])

        # Step 2: Resolve the Linked Art ID to get object details
        r2 = requests.get(
            item["id"], timeout=REQUEST_TIMEOUT,
            headers={"Accept": "application/ld+json"},
        )
        r2.raise_for_status()
        obj = r2.json()

        # Extract object number and title
        obj_num = None
        title = None
        artist = None
        for ib in obj.get("identified_by", []):
            if ib.get("type") == "Identifier" and not obj_num:
                obj_num = ib.get("content")
            if ib.get("type") == "Name" and not title:
                title = ib.get("content")

        # Extract artist from produced_by
        produced = obj.get("produced_by", {})
        carried = produced.get("carried_out_by", [])
        if carried:
            for ib2 in carried[0].get("identified_by", []):
                if ib2.get("type") == "Name":
                    artist = ib2.get("content")
                    break

        if not obj_num:
            return None

        title = title or "Untitled Artwork"
        description = f"{artist or 'Unknown Artist'} — Rijksmuseum, Amsterdam"

        # Step 3: Fetch the web page to get the og:image URL
        import re as _re
        web_url = f"https://www.rijksmuseum.nl/en/collection/{obj_num}"
        r3 = requests.get(
            web_url, timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
        )
        r3.raise_for_status()

        og = _re.search(r'property="og:image"\s+content="([^"]+)"', r3.text)
        if not og:
            return None

        image_url = og.group(1)
        # Convert to a larger size — replace the IIIF size parameter
        image_url = _re.sub(r'/\d+,\d+/', '/600,/', image_url)

        image_b64 = _download_and_process(image_url)
        if not image_b64:
            return None

        return _make_result(
            title=title,
            description=description,
            image_b64=image_b64,
            source_name="Rijksmuseum",
            source_url=web_url,
        )
    except Exception as e:
        print(f"      Rijksmuseum error: {e}")
        return None


def _fetch_library_of_congress(query):
    """Fetch a random historical image from the Library of Congress (no key required)."""
    try:
        page = random.randint(1, 5)
        resp = requests.get(
            "https://www.loc.gov/search/",
            params={
                "q": query, "fa": "online-format:image",
                "fo": "json", "c": 10, "sp": page,
            },
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": "DailyImagesApp/1.0"},
        )
        resp.raise_for_status()
        data = resp.json()

        results = data.get("results", [])
        # Filter to results with images
        results = [r for r in results if r.get("image_url")]
        if not results:
            return None

        item = random.choice(results)
        title = item.get("title", "Historical Image")
        description_list = item.get("description", [])
        description = description_list[0] if description_list else "Library of Congress Collection"
        if len(description) > 300:
            description = description[:297] + "..."

        image_urls = item.get("image_url", [])
        image_url = image_urls[0] if image_urls else ""

        if not image_url:
            return None

        # LoC image URLs may be relative
        if image_url.startswith("//"):
            image_url = "https:" + image_url

        image_b64 = _download_and_process(image_url)
        if not image_b64:
            return None

        return _make_result(
            title=title,
            description=description,
            image_b64=image_b64,
            source_name="Library of Congress",
            source_url=item.get("url", "https://www.loc.gov"),
        )
    except Exception as e:
        print(f"      Library of Congress error: {e}")
        return None


def _fetch_europeana(query, api_key):
    """Fetch a random historical/cultural image from Europeana."""
    if not api_key:
        return None

    try:
        start = random.randint(1, 30)
        resp = requests.get(
            "https://api.europeana.eu/record/v2/search.json",
            params={
                "wskey": api_key, "query": query, "media": True,
                "rows": 10, "start": start, "reusability": "open",
                "qf": "TYPE:IMAGE",
            },
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()

        items = data.get("items", [])
        if not items:
            return None

        item = random.choice(items)
        title_list = item.get("title", ["Historical Image"])
        title = title_list[0] if title_list else "Historical Image"
        desc_list = item.get("dcDescription", [])
        description = desc_list[0] if desc_list else "Europeana Collection"
        if len(description) > 300:
            description = description[:297] + "..."

        image_urls = item.get("edmIsShownBy", [])
        image_url = image_urls[0] if image_urls else ""

        if not image_url:
            # Try edmPreview as fallback
            previews = item.get("edmPreview", [])
            image_url = previews[0] if previews else ""

        if not image_url:
            return None

        image_b64 = _download_and_process(image_url)
        if not image_b64:
            return None

        return _make_result(
            title=title,
            description=description,
            image_b64=image_b64,
            source_name="Europeana",
            source_url=item.get("guid", "https://www.europeana.eu"),
        )
    except Exception as e:
        print(f"      Europeana error: {e}")
        return None


# ─────────────────────────────────────────────────────────────
#  DISPATCHER — routes source config to the right API handler
# ─────────────────────────────────────────────────────────────

def _fetch_single_source(source, api_keys):
    """
    Fetch one image from a single source config entry.
    Returns a result dict or None.
    """
    api = source.get("api", "")
    query = source.get("query", "")

    if api == "unsplash":
        return _fetch_unsplash(query, api_keys.get("unsplash", ""))
    elif api == "pexels":
        return _fetch_pexels(query, api_keys.get("pexels", ""))
    elif api == "pixabay":
        return _fetch_pixabay(query, api_keys.get("pixabay", ""))
    elif api == "nasa_apod":
        return _fetch_nasa_apod(api_keys.get("nasa", "DEMO_KEY"))
    elif api == "nasa_image_library":
        return _fetch_nasa_image_library(query)
    elif api == "nasa_epic":
        return _fetch_nasa_epic(api_keys.get("nasa", "DEMO_KEY"))
    elif api == "inaturalist":
        return _fetch_inaturalist(source.get("taxon_id"), query)
    elif api == "gbif":
        return _fetch_gbif(source.get("taxon_key"))
    elif api == "wikimedia":
        time.sleep(1)  # Rate-limit courtesy delay for Wikimedia
        return _fetch_wikimedia(query)
    elif api == "met_museum":
        return _fetch_met_museum(query)
    elif api == "art_institute":
        return _fetch_art_institute(query)
    elif api == "rijksmuseum":
        return _fetch_rijksmuseum(query)
    elif api == "library_of_congress":
        return _fetch_library_of_congress(query)
    elif api == "europeana":
        return _fetch_europeana(query, api_keys.get("europeana", ""))
    else:
        print(f"      Unknown API: {api}")
        return None


# ─────────────────────────────────────────────────────────────
#  MAIN ORCHESTRATOR
# ─────────────────────────────────────────────────────────────

def fetch_all_images(categories, api_keys):
    """
    Fetch images for all categories from all configured sources.

    Args:
        categories: list of category dicts from config.IMAGE_CATEGORIES
        api_keys: dict of API keys from config.get_api_keys()

    Returns:
        list of (section_name, [image_results]) tuples
    """
    all_sections = []

    for category in categories:
        section_name = category["name"]
        sources = category["sources"]
        images = []

        print(f"\n  {section_name}")

        for source in sources:
            api_name = source.get("api", "unknown")
            print(f"    → {api_name}...", end=" ")

            result = _fetch_single_source(source, api_keys)

            if result and result.get("image_b64"):
                images.append(result)
                print(f"OK ({result['source_name']})")
            else:
                # Record the failure
                images.append({
                    "title": f"{api_name} — {source.get('query', 'N/A')}",
                    "description": "",
                    "image_b64": None,
                    "source_name": api_name,
                    "source_url": "",
                    "error": "Failed to fetch image",
                })
                print("SKIP")

        # Only include images that succeeded
        successful = [img for img in images if img.get("error") is None]
        all_sections.append((section_name, successful))

        ok = len(successful)
        total = len(sources)
        print(f"  [{section_name}] {ok}/{total} images fetched.")

    return all_sections
