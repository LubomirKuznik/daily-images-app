"""
HTML Report Generator for Daily Images App
Builds a styled HTML email with embedded images (Base64 JPEGs).
Same dark-theme card-based layout as the Stock & Commodity Monitor.
"""

import os
from datetime import datetime
from config import OUTPUT_DIR


def _build_image_card(item):
    """Build HTML for a single image card: Title → Description → Image."""
    title = item.get("title", "Untitled")
    description = item.get("description", "")
    image_b64 = item.get("image_b64", "")
    source_name = item.get("source_name", "")
    source_url = item.get("source_url", "")

    image_html = ""
    if image_b64:
        image_html = (
            f'<div style="margin-top:10px;">'
            f'<img src="data:image/jpeg;base64,{image_b64}" '
            f'style="width:100%; border-radius:6px; display:block;" alt="{title}">'
            f'</div>'
        )

    source_html = ""
    if source_name:
        if source_url:
            source_html = (
                f'<div class="card-source">'
                f'<a href="{source_url}" target="_blank">{source_name}</a>'
                f'</div>'
            )
        else:
            source_html = f'<div class="card-source">{source_name}</div>'

    desc_html = ""
    if description:
        desc_html = f'<div class="card-description">{description}</div>'

    return f"""
    <div class="card">
        <div class="card-title">{title}</div>
        {desc_html}
        {image_html}
        {source_html}
    </div>
    """


def generate_html(all_sections):
    """
    Generate the full HTML report with all image sections.

    Args:
        all_sections: list of (section_name, [image_results]) tuples

    Returns:
        Path to the saved HTML file.
    """
    now = datetime.now()
    date_str = now.strftime("%B %d, %Y")
    time_str = now.strftime("%H:%M")
    file_date = now.strftime("%Y-%m-%d_%H-%M-%S")

    # Count stats
    total_images = sum(len(imgs) for _, imgs in all_sections)
    total_sections = len([s for s in all_sections if len(s[1]) > 0])
    total_sources = len(set(
        img["source_name"] for _, imgs in all_sections for img in imgs
    ))

    # Build section HTML
    sections_html = ""
    for section_name, images in all_sections:
        if not images:
            continue

        cards_html = ""
        for item in images:
            cards_html += _build_image_card(item)

        sections_html += f"""
        <div class="section">
            <h2>{section_name}</h2>
            <div class="cards">
                {cards_html}
            </div>
        </div>
        """

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Daily Images — {date_str}</title>
    <style>
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: #0f0f1a;
            color: #e0e0e0;
            line-height: 1.6;
            padding: 20px;
        }}
        .container {{
            max-width: 1300px;
            margin: 0 auto;
        }}
        header {{
            text-align: center;
            padding: 35px 20px;
            margin-bottom: 30px;
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);
            border: 1px solid #1e3a5f;
            border-radius: 12px;
        }}
        header h1 {{
            font-size: 2.2em;
            margin-bottom: 8px;
            background: linear-gradient(90deg, #f59e0b, #ef4444, #ec4899);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}
        header p {{
            color: #94a3b8;
            font-size: 0.95em;
        }}
        .stats {{
            display: flex;
            justify-content: center;
            gap: 20px;
            margin-top: 15px;
            font-size: 0.85em;
        }}
        .stats span {{
            background: rgba(245, 158, 11, 0.1);
            border: 1px solid rgba(245, 158, 11, 0.2);
            padding: 4px 14px;
            border-radius: 20px;
            color: #94a3b8;
        }}
        .section {{
            margin-bottom: 40px;
        }}
        .section h2 {{
            color: #ffffff;
            font-size: 1.4em;
            padding: 14px 20px;
            margin-bottom: 20px;
            background: linear-gradient(135deg, #7c2d12 0%, #ea580c 100%);
            border-radius: 8px;
        }}
        .cards {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
            gap: 16px;
        }}
        .card {{
            background: #1a1a2e;
            border: 1px solid #2d2d44;
            border-radius: 10px;
            padding: 18px;
            transition: border-color 0.2s;
        }}
        .card:hover {{
            border-color: #f59e0b;
        }}
        .card-title {{
            font-weight: 700;
            font-size: 1.1em;
            color: #f1f5f9;
            margin-bottom: 6px;
            line-height: 1.3;
        }}
        .card-description {{
            font-size: 0.85em;
            color: #94a3b8;
            margin-bottom: 8px;
            line-height: 1.5;
        }}
        .card-source {{
            font-size: 0.75em;
            color: #64748b;
            margin-top: 8px;
            text-align: right;
        }}
        .card-source a {{
            color: #f59e0b;
            text-decoration: none;
        }}
        .card-source a:hover {{
            text-decoration: underline;
        }}
        footer {{
            text-align: center;
            padding: 30px;
            color: #4a5568;
            font-size: 0.85em;
            margin-top: 20px;
        }}
        footer a {{
            color: #f59e0b;
            text-decoration: none;
        }}
        @media (max-width: 768px) {{
            .cards {{
                grid-template-columns: 1fr;
            }}
            header h1 {{
                font-size: 1.6em;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>📸 Daily Images</h1>
            <p>{date_str} at {time_str}</p>
            <div class="stats">
                <span>{total_images} images</span>
                <span>{total_sections} categories</span>
                <span>{total_sources} sources</span>
            </div>
        </header>

        {sections_html}

        <footer>
            Generated by Daily Images App &mdash; Images from
            <a href="https://unsplash.com">Unsplash</a>,
            <a href="https://www.pexels.com">Pexels</a>,
            <a href="https://api.nasa.gov">NASA</a>,
            <a href="https://www.metmuseum.org">The Met</a>,
            <a href="https://www.inaturalist.org">iNaturalist</a>
            &amp; more
        </footer>
    </div>
</body>
</html>"""

    # Save to file
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filename = f"daily_images_{file_date}.html"
    filepath = os.path.join(OUTPUT_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"\n  Report saved: {filepath}")
    return filepath
