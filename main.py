"""
Daily Images App — Main Entry Point

Usage:
    python main.py          → Generate report + email it
    python main.py --local  → Generate report only (no email, opens in browser)
"""

import os
import sys
import webbrowser
from dotenv import load_dotenv
from config import IMAGE_CATEGORIES, get_api_keys
from image_fetcher import fetch_all_images
from generator import generate_html
from emailer import send_report_email


def main():
    # Load .env file when running locally (ignored in Cloud Run where env vars are injected)
    if os.path.exists(".env"):
        load_dotenv()

    local_only = "--local" in sys.argv

    print("=" * 55)
    print("  DAILY IMAGES")
    print("=" * 55)

    # Step 1: Fetch images from all APIs
    print("\n[1/3] Fetching images from APIs...")
    api_keys = get_api_keys()
    all_sections = fetch_all_images(IMAGE_CATEGORIES, api_keys)

    total = sum(len(imgs) for _, imgs in all_sections)
    ok = sum(1 for _, imgs in all_sections for img in imgs if img.get("error") is None)
    print(f"\n  Total: {ok}/{total} images fetched successfully.")

    if ok == 0:
        print("\n  ERROR: No images fetched. Check API keys and network connection.")
        sys.exit(1)

    # Step 2: Generate HTML report
    print("\n[2/3] Generating HTML report...")
    report_path = generate_html(all_sections)

    # Step 3: Send email or open locally
    if local_only:
        print("\n[3/3] Local mode — skipping email.")
        abs_path = os.path.abspath(report_path)
        print(f"\n  Opening report in browser...")
        webbrowser.open(f"file:///{abs_path}")
    else:
        print("\n[3/3] Sending email...")
        try:
            send_report_email(report_path)
        except ValueError as e:
            print(f"\n  Email skipped: {e}")
            print("  Set EMAIL_PASSWORD env var to enable email.")
            # Still open locally as fallback
            abs_path = os.path.abspath(report_path)
            webbrowser.open(f"file:///{abs_path}")

    print("\n" + "=" * 55)
    print("  DONE")
    print("=" * 55)


if __name__ == "__main__":
    main()
