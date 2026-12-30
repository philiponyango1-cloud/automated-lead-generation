# Automated B2B Lead Generation & Enrichment Pipeline

`Python` `Pandas` `DNSPython` `BeautifulSoup` `GitHub Actions` `Web Scraping` `Data Cleaning` `Lead Scoring` `B2B Automation`

An end-to-end Python data pipeline that collects, cleans, validates, and scores public B2B leads automatically on a daily schedule using GitHub Actions.

## Pipeline Architecture

```mermaid
flowchart LR
    A[Public Business Listings] --> B[src/scraper.py]
    B --> C[(data/raw_leads.csv)]
    C --> D[src/cleaner_enricher.py]
    D --> E{DNS MX & Deduplication}
    E --> F[Lead Scoring 0-100]
    F --> G[(data/cleaned_leads.csv)]
    H[GitHub Actions Daily 8AM EAT] -.-> B
    H -.-> D
```
---

## Live Pipeline Proof (Click to View Data)
* **Raw Messy Input:** [`data/raw_leads.csv`](data/raw_leads.csv) — Contains duplicate entries, inconsistent casing, unformatted phone numbers, and invalid email domains.
* **Automated Clean Output:** [`data/cleaned_leads.csv`](data/cleaned_leads.csv) — Automatically deduplicated, DNS MX-verified, standardized to `+254` international format, and scored (`0–100`) by `github-actions[bot]`.

---

## Key Features
* **Automated Data Extraction (`src/scraper.py`):** Collects business names, websites, phone numbers, emails, and review metrics from public listings.
* **Data Cleaning & Deduplication (`pandas`):** Normalizes inconsistent text casing, formats local/international phone numbers (`+254`), and drops duplicate records.
* **DNS MX Email Verification (`dnspython`):** Checks email syntax and queries live DNS MX records to confirm the domain can receive mail—eliminating hard bounces before outreach.
* **Lead Quality Scoring (0–100):** Ranks prospects using weighted criteria (verified email, custom business domain vs. free webmail, active website, phone availability, and customer ratings).
* **Hands-Free Scheduling (`.github/workflows/run_pipeline.yml`):** Configured with GitHub Actions to run automatically every morning at **8:00 AM EAT** without manual intervention.

---

## Before & After Transformation Summary

| Business Name | Cleaned Phone | Email | MX Verified | Lead Score |
|---|---|---|---|---|
| **Lakeview Agrovet** | `+254712345678` | `info@lakeviewagro.co.ke` | `True` | **100** |
| **Nyanza Logistics Ltd** | `+254733987654` | `contact@gmail.com` | `True` | **85** |
| **Kisumu Fresh Supplies** | `+254722111222` | `sales@nonexistentdomain9999.com` | `False` | **10** |

---

## Quick Start

```bash
git clone https://github.com
cd automated-lead-generation
pip install -r requirements.txt
python src/cleaner_enricher.py
```

---

## Privacy & Compliance Notice
* All sample datasets included in this public repository use synthetic records for demonstration purposes.
* Live scraped outputs (`data/live_*.csv`) are excluded via `.gitignore` to protect business contact privacy.
* Users are responsible for complying with target website `robots.txt` rules, terms of service, and applicable data protection laws (including the Kenya Data Protection Act and GDPR).
