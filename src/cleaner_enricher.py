import re
import dns.resolver
import pandas as pd
from pathlib import Path
def clean_phone(phone: str) -> str:
    """Standardizes US (+1) and Kenyan (+254) phone numbers to E.164 format."""
    if pd.isna(phone):
        return ""
    digits = re.sub(r"\D", "", str(phone))
    # Kenyan local format (07XXXXXXXX or 01XXXXXXXX) -> +254
    if digits.startswith(("07", "01")) and len(digits) == 10:
        return "+254" + digits[1:]
    if digits.startswith("254") and len(digits) == 12:
        return "+" + digits
    # US/North American format (10 digits not starting with 0, or 11 digits starting with 1) -> +1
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

def run_pipeline(input_path: str, output_path: str) -> None:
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

    print(f"Processed {initial_count} raw rows -> {len(df)} unique leads saved to {output_path}")
    print(f"Valid emails verified: {df['email_valid'].sum()} / {len(df)}")

if __name__ == "__main__":
    run_pipeline("data/raw_leads.csv", "data/cleaned_leads.csv")
