# Automated B2B Lead Generation & Enrichment Pipeline

![Python](https://shields.io)
![Pandas](https://shields.io)
![GitHub Actions](https://shields.io)
![License](https://shields.io)

An end-to-end Python data pipeline that collects, cleans, validates, and scores public B2B leads automatically on a schedule using GitHub Actions.

---

## Key Features
* **Automated Data Extraction:** Pulls public business listings (names, websites, phone numbers, emails, and customer ratings) into structured CSV format.
* **Data Cleaning & Deduplication (`pandas`):** Standardizes inconsistent text casing, normalizes local/international phone numbers (`+254`), and removes duplicate records.
* **DNS MX Email Verification (`dnspython`):** Checks email syntax and queries live DNS MX records to confirm that the domain can receive mail—eliminating hard bounces before outreach.
* **Lead Quality Scoring (0–100):** Ranks prospects using weighted criteria (verified email, custom business domain vs. free webmail, active website, phone availability, and review metrics).
* **Hands-Free Scheduling:** Configured with GitHub Actions to run automatically on a schedule without manual intervention.

---

## Repository Structure
```text
automated-lead-generation/
├── .github/
│   └── workflows/
│       └── run_pipeline.yml      # Scheduled GitHub Actions workflow
├── data/
│   ├── raw_leads.csv             # Synthetic sample input data
│   └── cleaned_leads.csv         # Verified & scored sample output
├── src/
│   ├── scraper.py                # Public directory lead extractor
│   └── cleaner_enricher.py       # Deduplication, MX validation, & lead scoring
├── .gitignore                    # Excludes private/live lead exports
├── LICENSE                       # MIT License
├── requirements.txt              # Project dependencies
└── README.md                     # Project documentation
```

---

## Before & After Transformation Example

**Raw Input (`data/raw_leads.csv`):**

| business_name | website | email | phone | rating | reviews_count |
|---|---|---|---|---|---|
| Lakeview Agrovet | https://lakeviewagro.co.ke | info@lakeviewagro.co.ke | 0712345678 | 4.8 | 45 |
| lakeview agrovet | https://lakeviewagro.co.ke | info@lakeviewagro.co.ke | +254712345678 | 4.8 | 45 |
| Kisumu Fresh Supplies | | sales@nonexistentdomain9999.com | 0722-111-222 | 3.9 | 12 |

**Cleaned & Scored Output (`data/cleaned_leads.csv`):**

| business_name | phone_clean | email | email_valid | lead_score |
|---|---|---|---|---|
| Lakeview Agrovet | +254712345678 | info@lakeviewagro.co.ke | `True` | **100** |
| Kisumu Fresh Supplies | +254722111222 | sales@nonexistentdomain9999.com | `False` | **10** |

---

## Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com
cd automated-lead-generation
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Cleaning & Scoring Pipeline
```bash
python src/cleaner_enricher.py
```

---

## Privacy & Compliance Notice
* All sample datasets included in this public repository use synthetic records for demonstration purposes.
* Live scraped outputs (`data/live_*.csv`) are excluded via `.gitignore` to protect business contact privacy.
* Users are responsible for complying with target website `robots.txt` rules, terms of service, and applicable data protection regulations (such as the Kenya Data Protection Act and GDPR).

