> **Getting started?** See [README.md](README.md) for the step-by-step setup and deployment guide.

---

# Daily Images App

## What Does This App Do?

Every day, this app automatically collects beautiful photos and images from 14 different websites around the internet, puts them together into a nicely designed email, and sends it to you. The images cover 17 different topics — from NASA space photos to wildlife, famous landmarks, historical photos, and museum masterpieces.

Think of it as a **daily visual magazine** delivered straight to your inbox.

---

## What's in the Email?

Each email contains around **50 images** organised into 17 sections:

| # | Section | What You'll See |
|---|---------|-----------------|
| 1 | 🏛️ Landmarks & Famous Buildings | World Heritage sites, iconic architecture |
| 2 | 🚀 NASA Astronomy & Space | Space photos, the Astronomy Picture of the Day, Earth from space |
| 3 | 💻 IT Infrastructure | Server rooms, data centres, network equipment |
| 4 | 🌲 Ecosystems — Forests, Plants & Trees | Forests, rainforests, plant life |
| 5 | 🦁 Mammals | Lions, elephants, wolves, and other wildlife |
| 6 | 🐟 Fish & Marine Life | Fish, sharks, coral reef creatures |
| 7 | 🦋 Insects | Butterflies, beetles, dragonflies |
| 8 | 🦅 Birds | Eagles, parrots, hummingbirds |
| 9 | 🦎 Reptiles, Lizards & Amphibians | Snakes, lizards, frogs |
| 10 | 🍄 Fungi & Mushrooms | Wild mushrooms and fungal life |
| 11 | 👤 Humans & Culture | People, portraits, cultural moments |
| 12 | 🔬 Macro Photography | Extreme close-up shots of tiny subjects |
| 13 | 🌊 Underwater & Ocean Worlds | Coral reefs, deep sea, ocean life |
| 14 | ⛈️ Weather Phenomena | Lightning, auroras, storms, rainbows |
| 15 | 📜 Historical & Vintage Photos | Old photographs from archives and museums |
| 16 | 🎨 Art & Museum Masterpieces | Paintings from The Met, Rijksmuseum, Art Institute of Chicago |
| 17 | 🌋 Geology & Earth Formations | Volcanoes, canyons, geological features |

Every image has a **title** and a **description** so you know what you're looking at and where it came from.

The images are **different every day** — each run picks random photos from each source, so you'll rarely see the same image twice.

---

## Email Design

The email uses a **dark theme** with a modern card-based layout:

- Dark background with orange/amber accents
- Each image is displayed inside its own card with title and description
- Cards are grouped by category with section headers
- Responsive design — looks good on desktop and mobile
- Works correctly in Gmail, ProtonMail, and other email clients

This follows the same design style as the Stock app.

---

## Where Do the Images Come From?

The app pulls images from **14 different free websites and APIs** (an API is simply a way for the app to request data from a website automatically):

### Photo Libraries (need a free account to get a key)

| Source | What It Provides | Free Allowance |
|--------|-----------------|----------------|
| [Unsplash](https://unsplash.com) | High-quality professional photography | 50 requests per hour |
| [Pexels](https://www.pexels.com) | Free stock photos | 200 requests per hour |
| [Pixabay](https://pixabay.com) | Free community-contributed images | 100 requests per minute |
| [Europeana](https://www.europeana.eu) | European cultural heritage photos | Generous free tier |

### Space & Science (need a free NASA key)

| Source | What It Provides | Free Allowance |
|--------|-----------------|----------------|
| [NASA APOD](https://apod.nasa.gov) | Astronomy Picture of the Day — a new space image daily | 1,000 requests per hour |
| [NASA Image Library](https://images.nasa.gov) | Searchable archive of NASA's photos | Free, no key needed |
| [NASA EPIC](https://epic.gsfc.nasa.gov) | Daily photos of Earth taken from deep space | 1,000 requests per hour |

### Nature & Wildlife (completely free, no key needed)

| Source | What It Provides |
|--------|-----------------|
| [iNaturalist](https://www.inaturalist.org) | Community nature observations — mammals, birds, insects, fish, plants, fungi, reptiles |
| [GBIF](https://www.gbif.org) | Global Biodiversity Information Facility — millions of species occurrence photos from museums, research institutions, and citizen scientists worldwide |

The app uses **two** nature sources (iNaturalist and GBIF) to double the variety of wildlife, plant, and fungi photos. Both sources cover all 7 nature categories (plants, mammals, fish, insects, birds, reptiles, and fungi), so each nature section gets at least 2 nature photos every day.

### Art & Museums (completely free, no key needed)

| Source | What It Provides |
|--------|-----------------|
| [The Met Museum](https://www.metmuseum.org) | 470,000+ artworks — paintings, sculptures, artefacts |
| [Art Institute of Chicago](https://www.artic.edu) | High-resolution artworks with descriptions |
| [Rijksmuseum](https://www.rijksmuseum.nl) | Dutch masters — Rembrandt, Vermeer, and more |

### History & Reference (free, some need a key)

| Source | What It Provides |
|--------|-----------------|
| [Library of Congress](https://www.loc.gov) | Millions of digitised historical photos |
| [Wikimedia Commons](https://commons.wikimedia.org) | Public domain images of landmarks and geology |

---

## Which Sources Need API Keys?

An **API key** is like a free password that identifies your app to the website. Some sources need one, others don't.

### Works without any key (about 20 images per run)
- iNaturalist (used in 7 nature categories — plants, mammals, fish, insects, birds, reptiles, fungi)
- GBIF (used in the same 7 nature categories, giving a second photo for each)
- Wikimedia Commons
- Library of Congress
- The Met Museum
- Art Institute of Chicago
- Rijksmuseum
- NASA Image Library
- NASA APOD (uses a shared demo key — slower but works)

### Works better with a free key (adds ~30 more images per run)
- **Unsplash** — used in 9 categories → [Get a free key here](https://unsplash.com/oauth/applications)
- **Pexels** — used in 6 categories → [Get a free key here](https://www.pexels.com/api/new/)
- **Pixabay** — used in 6 categories → [Get a free key here](https://pixabay.com/api/docs/)
- **Europeana** — used in 1 category → [Get a free key here](https://pro.europeana.eu/page/get-api)
- **NASA** — improves reliability of APOD, EPIC → [Get a free key here](https://api.nasa.gov/)

All keys are stored in a file called `.env` inside the `Daily images` folder. Create it by copying the format shown above and filling in your keys.

---

## How Does It Work? (Step by Step)

```
Step 1 → FETCH IMAGES
         The app contacts all 14 websites, downloads one random image
         from each source, resizes it (max 600px wide), and compresses
         it to JPEG at 80% quality to keep the email small.

Step 2 → BUILD THE EMAIL
         All images are arranged into a styled HTML email, grouped by
         category, with titles and descriptions.

Step 3 → SEND or SAVE
         In production: sends the email via Gmail to 3 recipients.
         In local/test mode: saves the email as an HTML file and opens
         it in your browser.
```

If any single website is down or slow, the app simply skips that image and continues with the rest. The email still sends with whatever images were successfully fetched.

---

## App Files

| File | What It Does |
|------|-------------|
| `main.py` | Runs the whole process — fetch, build, send |
| `config.py` | Settings: which categories to include, API keys, email recipients |
| `image_fetcher.py` | Talks to all 14 websites, downloads and processes images |
| `generator.py` | Builds the HTML email layout |
| `emailer.py` | Sends the email through Gmail |
| `requirements.txt` | Lists the Python libraries the app needs |
| `Dockerfile` | Instructions for packaging the app into a container for the cloud |
| `.env` | Your personal API keys (not shared — you create this yourself) |

---

## How to Run It Locally (Testing)

1. Make sure Python 3.11+ is installed
2. Install the required libraries:
   ```
   pip install -r requirements.txt
   ```
3. Create a `.env` file with your API keys (see the "Which Sources Need API Keys?" section above for signup links)
4. Run the app in local/test mode:
   ```
   python main.py --local
   ```
   This fetches all images, builds the email, and opens it in your browser — **no email is sent**.

To actually send the email, run without `--local`:
```
python main.py
```
This requires the `EMAIL_PASSWORD` to be set in `.env` (a Gmail App Password — generated at https://myaccount.google.com/apppasswords).

---

## Email Recipients

The email is sent from **your-sender@gmail.com** to:
- recipient1@example.com
- recipient2@example.com
- recipient3@example.com

These are configured in `config.py` and can be changed at any time.

---

## Deployment (Google Cloud)

- **Platform:** Google Cloud Run Jobs
- **Project:** your-gcp-project-id
- **Region:** your-preferred-region
- **Schedule:** Runs automatically every day at 9:00 AM CET via Cloud Scheduler
- **Container:** Python 3.11-slim Docker image stored in Artifact Registry
- API keys are stored as Google Cloud secrets (not in the container itself)
- **Scheduler name:** `your-scheduler-name`

---

## Technical Details

| Setting | Value |
|---------|-------|
| Max image width | 600 pixels |
| JPEG quality | 80% |
| API timeout | 15 seconds per request |
| Email format | HTML with inline images |
| Gmail compatibility | CID attachments (Gmail) + data URIs (ProtonMail/other) |
| Runtime | Python 3.11 |
| Libraries | requests, Pillow, python-dotenv |

---

## Known Quirks

- **NASA EPIC** sometimes returns a server error (503) — this is on NASA's side, not ours. The app handles it gracefully and skips that image.
- **Wikimedia Commons** has rate limiting — the app adds a 1-second delay between Wikimedia requests to avoid being blocked.
- **iNaturalist** occasionally returns observations without a usable photo — the app simply picks a different one.
- **GBIF** works similarly to iNaturalist — if a particular observation has no downloadable photo, the app tries the next one from the results.
- **Rijksmuseum** uses a newer free API that doesn't require a key. It works by searching their collection database and extracting the image from the artwork's web page.

---

## Status

✅ **Built, tested, and deployed** — all 17 categories working, about 50 images per run from 14 sources, running daily at 9:00 AM CET.
