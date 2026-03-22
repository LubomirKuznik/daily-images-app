# Daily Images App

A Python app that fetches beautiful photos from 14 free sources every day, assembles them into a styled email organised into 17 categories, and sends it to you.

For full technical details, architecture notes, known quirks, and deployment specifics, see [DEVELOPMENT.md](DEVELOPMENT.md).

---

## What You'll Need

- Python 3.11 or later
- A Gmail account to send from (with an **App Password** — not your regular Gmail password)
- Optional: free API keys for Unsplash, Pexels, Pixabay, Europeana, and NASA (the app works without them but shows fewer images)

---

## Step 1 — Clone the Repository

```
git clone https://github.com/your-username/daily-images-app.git
cd daily-images-app
```

---

## Step 2 — Install Dependencies

```
pip install -r requirements.txt
```

This installs: `requests`, `Pillow`, `python-dotenv`.

---

## Step 3 — Get Your API Keys (Optional but Recommended)

All 14 image sources are **free**. About 9 of them work with no key at all. Five sources give more images with a free key:

| Key | What It Unlocks | Sign Up |
|-----|----------------|---------|
| Unsplash | High-quality photography used in 9 categories — 50 requests/hour free | [unsplash.com/oauth/applications](https://unsplash.com/oauth/applications) |
| Pexels | Free stock photos used in 6 categories — 200 requests/hour free | [pexels.com/api/new](https://www.pexels.com/api/new/) |
| Pixabay | Community photos used in 6 categories — 100 requests/minute free | [pixabay.com/api/docs](https://pixabay.com/api/docs/) |
| Europeana | European cultural heritage photos used in 1 category — generous free tier | [pro.europeana.eu/page/get-api](https://pro.europeana.eu/page/get-api) |
| NASA | NASA APOD, EPIC earth photos — uses a shared demo key without one, but it's slower | [api.nasa.gov](https://api.nasa.gov/) |

Without any keys, the app still sends around **20 images** per run using the keyless sources. With all keys, you'll get about **50 images**.

---

## Step 4 — Create Your `.env` File

In the `daily-images-app` folder, create a file called `.env` (no extension). Copy `.env.example` and fill in your values:

```
EMAIL_SENDER=your-sender@gmail.com
EMAIL_PASSWORD=your-gmail-app-password-here
UNSPLASH_ACCESS_KEY=your-unsplash-access-key-here
PEXELS_API_KEY=your-pexels-api-key-here
PIXABAY_API_KEY=your-pixabay-api-key-here
EUROPEANA_API_KEY=your-europeana-api-key-here
NASA_API_KEY=your-nasa-api-key-here
```

Leave any key blank if you haven't signed up for it — the app will simply skip those sources.

**How to get a Gmail App Password:**
1. Go to [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. Sign in and click **Create a new app password**
3. Give it a name (e.g. "Daily Images"), click **Create**
4. Copy the 16-character password into `EMAIL_PASSWORD` (without spaces)

> Gmail App Passwords require 2-Step Verification to be enabled on your account.

---

## Step 5 — Configure Recipients

Open `config.py` and update these two lines:

```python
DEFAULT_SENDER = "your-sender@gmail.com"
DEFAULT_RECIPIENTS = [
    "recipient1@example.com",
    "recipient2@example.com",
]
```

You can add or remove recipients as needed.

---

## Step 6 — Run Locally (Test Mode)

```
python main.py --local
```

This fetches all images, builds the email, and **opens it in your browser**. No email is sent. Use this to verify everything looks correct before sending.

---

## Step 7 — Send the Email

```
python main.py
```

This runs the full pipeline and sends the email to everyone in `DEFAULT_RECIPIENTS`. Requires `EMAIL_SENDER` and `EMAIL_PASSWORD` to be set in `.env`.

---

## Step 8 — Deploy to Google Cloud (Scheduled Daily Runs)

To have the email sent automatically every morning, deploy the app to **Google Cloud Run Jobs** with a Cloud Scheduler trigger.

### Prerequisites

- [Google Cloud account](https://cloud.google.com/) (free tier available)
- [Google Cloud CLI (`gcloud`)](https://cloud.google.com/sdk/docs/install) installed and authenticated
- Docker installed locally (for building the container image)

### 8.1 — Create a Google Cloud Project

In the [Google Cloud Console](https://console.cloud.google.com/), create a new project and note the **Project ID**.

Enable these APIs in your project:
- Cloud Run API
- Cloud Scheduler API
- Artifact Registry API
- Secret Manager API

### 8.2 — Store API Keys as Secrets

Store each sensitive value in **Secret Manager** so they are never baked into the container:

```
echo -n "your-gmail-app-password"    | gcloud secrets create EMAIL_PASSWORD        --data-file=-
echo -n "your-unsplash-access-key"   | gcloud secrets create UNSPLASH_ACCESS_KEY   --data-file=-
echo -n "your-pexels-api-key"        | gcloud secrets create PEXELS_API_KEY        --data-file=-
echo -n "your-pixabay-api-key"       | gcloud secrets create PIXABAY_API_KEY       --data-file=-
echo -n "your-europeana-api-key"     | gcloud secrets create EUROPEANA_API_KEY     --data-file=-
echo -n "your-nasa-api-key"          | gcloud secrets create NASA_API_KEY          --data-file=-
```

### 8.3 — Build and Push the Docker Image

Replace `YOUR_PROJECT_ID` and `YOUR_REGION` throughout (e.g. `europe-west1`):

```
gcloud auth configure-docker YOUR_REGION-docker.pkg.dev

gcloud artifacts repositories create daily-images \
  --repository-format=docker \
  --location=YOUR_REGION

docker build -t YOUR_REGION-docker.pkg.dev/YOUR_PROJECT_ID/daily-images/app:latest .

docker push YOUR_REGION-docker.pkg.dev/YOUR_PROJECT_ID/daily-images/app:latest
```

### 8.4 — Create the Cloud Run Job

```
gcloud run jobs create daily-images-job \
  --image=YOUR_REGION-docker.pkg.dev/YOUR_PROJECT_ID/daily-images/app:latest \
  --region=YOUR_REGION \
  --set-env-vars="EMAIL_SENDER=your-sender@gmail.com" \
  --set-secrets="EMAIL_PASSWORD=EMAIL_PASSWORD:latest,UNSPLASH_ACCESS_KEY=UNSPLASH_ACCESS_KEY:latest,PEXELS_API_KEY=PEXELS_API_KEY:latest,PIXABAY_API_KEY=PIXABAY_API_KEY:latest,EUROPEANA_API_KEY=EUROPEANA_API_KEY:latest,NASA_API_KEY=NASA_API_KEY:latest"
```

Test it runs successfully:

```
gcloud run jobs execute daily-images-job --region=YOUR_REGION
```

### 8.5 — Schedule Daily Runs

```
gcloud scheduler jobs create http daily-images-schedule \
  --location=YOUR_REGION \
  --schedule="0 9 * * *" \
  --time-zone="Europe/Zurich" \
  --uri="https://YOUR_REGION-run.googleapis.com/apis/run.googleapis.com/v1/namespaces/YOUR_PROJECT_ID/jobs/daily-images-job:run" \
  --oauth-service-account-email=YOUR_SERVICE_ACCOUNT@YOUR_PROJECT_ID.iam.gserviceaccount.com \
  --http-method=POST
```

The `--schedule="0 9 * * *"` means every day at 9:00 AM. Adjust the time and timezone as needed.

### 8.6 — Update the Image After Code Changes

```
docker build -t YOUR_REGION-docker.pkg.dev/YOUR_PROJECT_ID/daily-images/app:latest .
docker push YOUR_REGION-docker.pkg.dev/YOUR_PROJECT_ID/daily-images/app:latest

gcloud run jobs update daily-images-job \
  --image=YOUR_REGION-docker.pkg.dev/YOUR_PROJECT_ID/daily-images/app:latest \
  --region=YOUR_REGION
```

---

## Image Sources at a Glance

| # | Source | Free? | Key Needed? |
|---|--------|-------|------------|
| 1 | Unsplash | ✅ Free | Yes (recommended) |
| 2 | Pexels | ✅ Free | Yes (recommended) |
| 3 | Pixabay | ✅ Free | Yes (recommended) |
| 4 | Europeana | ✅ Free | Yes (recommended) |
| 5 | NASA APOD | ✅ Free | Yes (recommended) |
| 6 | NASA Image Library | ✅ Free | No |
| 7 | NASA EPIC | ✅ Free | Yes (recommended) |
| 8 | iNaturalist | ✅ Free | No |
| 9 | GBIF | ✅ Free | No |
| 10 | The Met Museum | ✅ Free | No |
| 11 | Art Institute of Chicago | ✅ Free | No |
| 12 | Rijksmuseum | ✅ Free | No |
| 13 | Library of Congress | ✅ Free | No |
| 14 | Wikimedia Commons | ✅ Free | No |

---

## More Details

For full technical documentation — including how each image source works, email categories, known quirks, and advanced deployment notes — see [DEVELOPMENT.md](DEVELOPMENT.md).
