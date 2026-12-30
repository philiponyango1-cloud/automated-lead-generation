# Automated B2B Lead Generation & Enrichment Pipeline

`Python` `Pandas` `DNSPython` `BeautifulSoup` `GitHub Actions` `Web Scraping` `Data Cleaning` `Lead Scoring` `B2B Automation`

An end-to-end Python data pipeline that collects, cleans, validates, and scores public B2B leads automatically on a daily schedule using GitHub Actions.

## Pipeline Architecture

<table>
  <tr>
    <td align="center">
      <img src="https://raw.githubusercontent.com/philiponyango1-cloud/automated-lead-generation/main/outputs/lead_cleaning_summary.png" alt="Before and After Lead Cleaning Summary" width="100%">
      <br><sub><b>Figure 1:</b> Before vs. After Lead Cleaning Funnel &amp; Lead Quality Scores</sub>
    </td>
  </tr>
</table>

```mermaid
flowchart TD
    A["<b>Public Business Listings</b>"] --> B["<b>src/scraper.py</b><br/>Contact Extraction"]
    B --> C[("<b>data/raw_leads.csv</b>")]
    C --> D["<b>src/cleaner_enricher.py</b><br/>Pandas Cleaning"]
    D --> E{"<b>DNS MX &<br/>Deduplication</b>"}
    E --> F["<b>Lead Scoring<br/>(0–100)</b>"]
    F --> G[("<b>data/cleaned_leads.csv</b><br/>Verified Output")]
    H["<b>GitHub Actions</b><br/>Daily 8:00 AM EAT"] -.-> B
    H -.-> D

    style A fill:#1e40af,stroke:#93c5fd,stroke-width:2px,color:#ffffff
    style B fill:#0369a1,stroke:#7dd3fc,stroke-width:2px,color:#ffffff
    style C fill:#334155,stroke:#cbd5e1,stroke-width:2px,color:#ffffff
    style D fill:#0f766e,stroke:#5eead4,stroke-width:2px,color:#ffffff
    style E fill:#b45309,stroke:#fcd34d,stroke-width:2px,color:#ffffff
    style F fill:#6d28d9,stroke:#c4b5fd,stroke-width:2px,color:#ffffff
    style G fill:#15803d,stroke:#86efac,stroke-width:2px,color:#ffffff
    style H fill:#be123c,stroke:#fda4af,stroke-width:2px,color:#ffffff
    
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
