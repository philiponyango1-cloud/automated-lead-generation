import re
import time
import yaml
import requests
import pandas as pd
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urljoin, urlparse

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; B2BLeadResearchBot/1.0)"
}

IGNORE_EMAIL_PREFIXES = ("noreply@", "no-reply@", "donotreply@", "sentry@", "example@")

def load_config(config_path: str = "config.yaml") -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def find_contact_pages(soup: BeautifulSoup, base_url: str) -> list[str]:
    """Finds internal /contact or /about URLs on the same domain."""
    base_domain = urlparse(base_url).netloc
    links = set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if any(word in href.lower() for word in ("contact", "about", "team")):
            full_url = urljoin(base_url, href)
            if urlparse(full_url).netloc == base_domain:
                links.add(full_url)
    return list(links)[:2]  # Limit to 2 subpages per site for polite, fast crawling

def parse_page_signals(html: str, keywords: list[str]) -> dict:
    """Extracts emails, +1/+254 phone numbers, and industry keyword hits from HTML."""
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)
    text_lower = text.lower()

    # 1. Extract and clean emails
    raw_emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", html)
    valid_emails = [
        e.lower() for e in raw_emails
        if not e.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".css", ".js"))
        and not e.lower().startswith(IGNORE_EMAIL_PREFIXES)
    ]

    # 2. Extract US (+1) and Kenyan (+254) phone numbers
    phones = re.findall(
        r"(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}|(?:\+254|0)[17]\d{8}",
        text,
    )

    # 3. Count industry keyword matches
    keyword_hits = sum(1 for kw in keywords if kw.lower() in text_lower)

    return {
        "emails": valid_emails,
        "phones": [p.strip() for p in phones],
        "keyword_hits": keyword_hits,
        "soup": soup,
    }

def enrich_business(item: dict, keywords: list[str]) -> dict:
    """Crawls homepage and contact page to collect verified contact details and industry fit."""
    url = item.get("website", "").strip()
    found_emails = []
    found_phones = []
    total_hits = 0

    if url:
        try:
            resp = requests.get(url, headers=HEADERS, timeout=10)
            resp.raise_for_status()
            home_data = parse_page_signals(resp.text, keywords)
            found_emails.extend(home_data["emails"])
            found_phones.extend(home_data["phones"])
            total_hits += home_data["keyword_hits"]

            # Check /contact or /about subpages if email wasn't on homepage
            if not found_emails:
                for sub_url in find_contact_pages(home_data["soup"], url):
                    time.sleep(1.0)
                    sub_resp = requests.get(sub_url, headers=HEADERS, timeout=10)
                    if sub_resp.ok:
                        sub_data = parse_page_signals(sub_resp.text, keywords)
                        found_emails.extend(sub_data["emails"])
                        found_phones.extend(sub_data["phones"])
                        total_hits += sub_data["keyword_hits"]
        except Exception as exc:
            print(f"Skipping {url}: {exc}")

    return {
        "business_name": item.get("business_name", ""),
        "website": url,
        "email": found_emails[0] if found_emails else item.get("email", ""),
        "phone": found_phones[0] if found_phones else item.get("phone", ""),
        "rating": item.get("rating", ""),
        "reviews_count": item.get("reviews_count", ""),
        "industry_keyword_hits": total_hits,
    }

def run_scraper(config_path: str = "config.yaml", output_path: str = "data/live_scraped_leads.csv") -> None:
    cfg = load_config(config_path)
    industry = cfg["campaign"]["industry_name"]
    keywords = cfg["campaign"].get("industry_keywords", [])
    targets = cfg.get("targets", [])

    print(f"Starting enrichment for industry: {industry} ({len(targets)} targets)")
    rows = []
    for item in targets:
        rows.append(enrich_business(item, keywords))
        time.sleep(1.5)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output_path, index=False)
    print(f"Saved {len(rows)} enriched records to {output_path}")

if __name__ == "__main__":
    run_scraper()
