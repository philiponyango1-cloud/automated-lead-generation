import re
import time
import requests
import pandas as pd
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urljoin

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; LeadResearchBot/1.0)"
}

def extract_contacts_from_site(url: str) -> dict:
    """Fetches a public business website and extracts visible email addresses and phone numbers."""
    result = {"email": "", "phone": ""}
    if not url:
        return result
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        text = resp.text

        emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
        clean_emails = [
            e.lower() for e in emails
            if not e.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"))
        ]
        if clean_emails:
            result["email"] = clean_emails[0]

        phones = re.findall(r"(?:\+254|0)[17]\d{8}", re.sub(r"[\s-]", "", text))
        if phones:
            result["phone"] = phones[0]
    except Exception as exc:
        print(f"Skipping {url}: {exc}")
    return result

def scrape_targets(targets: list[dict], output_path: str) -> None:
    """Enriches a target list of public business URLs and writes raw leads to CSV."""
    rows = []
    for item in targets:
        contacts = extract_contacts_from_site(item.get("website", ""))
        rows.append({
            "business_name": item.get("business_name", ""),
            "website": item.get("website", ""),
            "email": contacts["email"] or item.get("email", ""),
            "phone": contacts["phone"] or item.get("phone", ""),
            "rating": item.get("rating", ""),
            "reviews_count": item.get("reviews_count", ""),
        })
        time.sleep(1.5)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output_path, index=False)
    print(f"Saved {len(rows)} scraped records to {output_path}")

if __name__ == "__main__":
    sample_targets = [
        {"business_name": "Example Business", "website": "https://example.com", "rating": 4.6, "reviews_count": 30}
    ]
    scrape_targets(sample_targets, "data/raw_leads.csv")
