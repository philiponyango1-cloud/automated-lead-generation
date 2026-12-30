import re
import dns.resolver
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

def clean_phone(phone: str) -> str:
    """Standardizes US (+1) and Kenyan (+254) phone numbers to E.164 format."""
    if pd.isna(phone):
        return ""
    digits = re.sub(r"\D", "", str(phone))
    if digits.startswith(("07", "01")) and len(digits) == 10:
        return "+254" + digits[1:]
    if digits.startswith("254") and len(digits) == 12:
        return "+" + digits
    if len(digits) == 10 and not digits.startswith("0"):
        return "+1" + digits
    if digits.startswith("1") and len(digits) == 11:
        return "+" + digits
    return "+" + digits if digits else ""

def validate_email_mx(email: str) -> bool:
    """Checks email syntax and verifies the domain has active MX mail servers."""
    if pd.isna(email) or not isinstance(email, str):
        return False
    email = email.strip().lower()
    if not re.match(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$", email):
        return False
    domain = email.split("@")[1]
    try:
        records = dns.resolver.resolve(domain, "MX", lifetime=3.0)
        return len(records) > 0
    except Exception:
        return False

def score_lead(row: pd.Series) -> int:
    """Calculates a lead quality score from 0 to 100 based on contact completeness and reputation."""
    score = 0
    if row["email_valid"]:
        score += 40
        if not row["email"].endswith(("@gmail.com", "@yahoo.com", "@hotmail.com")):
            score += 15
    if pd.notna(row["website"]) and str(row["website"]).strip() != "":
        score += 20
    if row["phone_clean"] != "":
        score += 10
    if pd.notna(row["rating"]) and float(row["rating"]) >= 4.2:
        score += 10
    if pd.notna(row["reviews_count"]) and int(row["reviews_count"]) >= 20:
        score += 5
    return min(score, 100)

def generate_visual_report(raw_count: int, df: pd.DataFrame, chart_path: str) -> None:
    """Creates a clean 2-panel Before & After figure comparing raw vs. verified leads."""
    Path(chart_path).parent.mkdir(parents=True, exist_ok=True)
    plt.style.use("seaborn-v0_8-whitegrid")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), dpi=150)

    stages = ["Raw Input\nRecords", "Unique\nBusinesses", "Formatted\nPhones", "MX-Verified\nEmails"]
    counts = [
        raw_count,
        len(df),
        int((df["phone_clean"] != "").sum()),
        int(df["email_valid"].sum()),
    ]
    colors_1 = ["#94a3b8", "#0284c7", "#0d9488", "#16a34a"]
    bars1 = ax1.bar(stages, counts, color=colors_1, width=0.55)
    ax1.set_title("Before vs. After Data Cleaning", fontsize=12, fontweight="bold", pad=12)
    ax1.set_ylabel("Record Count", fontsize=10)
    ax1.set_ylim(0, max(counts) + 1.5)
    for bar in bars1:
        yval = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, yval + 0.15, str(int(yval)),
                 ha="center", va="bottom", fontweight="bold", fontsize=10)

    df_sorted = df.sort_values(by="lead_score", ascending=True)
    colors_2 = ["#16a34a" if s >= 80 else "#f59e0b" if s >= 50 else "#dc2626" for s in df_sorted["lead_score"]]
    bars2 = ax2.barh(df_sorted["business_name"], df_sorted["lead_score"], color=colors_2, height=0.55)
    ax2.set_title("Lead Quality Score (0–100)", fontsize=12, fontweight="bold", pad=12)
    ax2.set_xlabel("Quality Score", fontsize=10)
    ax2.set_xlim(0, 115)
    for bar in bars2:
        xval = bar.get_width()
        ax2.text(xval + 2, bar.get_y() + bar.get_height() / 2, f"{int(xval)}",
                 va="center", ha="left", fontweight="bold", fontsize=10)

    plt.tight_layout()
    plt.savefig(chart_path, bbox_inches="tight")
    plt.close()

def run_pipeline(input_path: str, output_path: str, chart_path: str) -> None:
    df = pd.read_csv(input_path)
    initial_count = len(df)

    df["business_name"] = df["business_name"].astype(str).str.strip().str.title()
    df["email"] = df["email"].fillna("").astype(str).str.strip().str.lower()
    df["website"] = df["website"].fillna("").astype(str).str.strip().str.lower()
    df["phone_clean"] = df["phone"].apply(clean_phone)

    df = df.drop_duplicates(subset=["business_name", "phone_clean"], keep="first").copy()
    df["email_valid"] = df["email"].apply(validate_email_mx)
    df["lead_score"] = df.apply(score_lead, axis=1)
    df = df.sort_values(by="lead_score", ascending=False)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    generate_visual_report(initial_count, df, chart_path)

    print(f"Processed {initial_count} raw rows -> {len(df)} unique leads saved to {output_path}")
    print(f"Saved Before/After visual figure to {chart_path}")

if __name__ == "__main__":
    run_pipeline("data/raw_leads.csv", "data/cleaned_leads.csv", "outputs/lead_cleaning_summary.png")
