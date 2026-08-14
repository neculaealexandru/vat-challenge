import pandas as pd
import requests
from bs4 import BeautifulSoup
from ddgs import DDGS
import re
import time

df = pd.read_csv("data/sample_companies.csv")
df.columns = df.columns.str.strip()

companies = df["CompanyName"].tolist()[40:100]

vat_pattern = re.compile(r"GB\s?\d{3}\s?\d{4}\s?\d{2}")

BLOCKED_DOMAINS = [
    "company-information.service.gov.uk", "wikipedia.org", "facebook.com",
    "linkedin.com", "companiesintheuk.co.uk", "techcommunity.microsoft.com",
    "twitter.com", "x.com", "instagram.com", "companieslist.co.uk",
    "checkcompany.co.uk", "companycheck.co.uk", "endole.co.uk",
    "booking.com", "navyfederal.org", "grokipedia.com", "opengovuk.com",
    "dnb.com", "bizdb.co.uk", "youtube.com", "manutd.com", "yell.com",
    "cylex-uk.co.uk", "ukcompanydir.com", "tripadvisor", "realestate.com.au",
]

def is_valid_url(url):
    return not any(blocked in url for blocked in BLOCKED_DOMAINS)

def find_vat_on_site(base_url, homepage_text):
    matches = vat_pattern.findall(homepage_text)
    if matches:
        return matches[0], base_url, homepage_text

    soup = BeautifulSoup(homepage_text, "html.parser")
    candidate_links = []
    for link in soup.find_all("a", href=True):
        href = link["href"].lower()
        if any(kw in href for kw in ["terms", "contact", "legal", "privacy"]):
            candidate_links.append(link["href"])

    for href in candidate_links[:3]:
        try:
            full_url = href if href.startswith("http") else base_url.rstrip("/") + "/" + href.lstrip("/")
            sub_page = requests.get(full_url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
            sub_matches = vat_pattern.findall(sub_page.text)
            if sub_matches:
                return sub_matches[0], full_url, sub_page.text
        except Exception:
            continue

    return None, None, homepage_text

results = []

for name in companies:
    row = df[df["CompanyName"] == name].iloc[0]
    town = str(row.get("RegAddress.PostTown", "")).strip()
    print(f"\n--- {name} ({town}) ---")

    try:
        with DDGS() as ddgs:
            search_results = list(ddgs.text(f"{name} {town} official website", max_results=5))

        if not search_results:
            print("Niciun rezultat de căutare.")
            results.append({"company": name, "town": town, "url": None, "vat_found": None, "town_match": None})
            continue

        valid_results = [r for r in search_results if is_valid_url(r["href"])]
        if not valid_results:
            print("Niciun rezultat valid.")
            results.append({"company": name, "town": town, "url": None, "vat_found": "NO_VALID_SITE", "town_match": None})
            continue

        url = valid_results[0]["href"]
        page = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})

        vat, found_on, page_text = find_vat_on_site(url, page.text)
        town_match = town.lower() in page_text.lower() if town else None

        print(f"Site: {url} | VAT: {vat} | Oraș potrivit: {town_match}")
        if vat and town_match is False:
            print("⚠️  ATENȚIE: posibil mismatch!")

        results.append({
            "company": name, "town": town, "url": url, "vat_found": vat,
            "vat_page": found_on, "town_match": town_match
        })

    except Exception as e:
        print("Eroare:", e)
        results.append({"company": name, "town": town, "url": None, "vat_found": f"ERROR: {e}", "town_match": None})

    time.sleep(2)

results_df = pd.DataFrame(results)
results_df.to_csv("data/auto_search_results_v5.csv", index=False)
print("\n\n=== REZUMAT FINAL ===")
print(f"Total procesate: {len(results_df)}")
print(f"VAT găsite: {results_df['vat_found'].apply(lambda x: bool(x) and 'GB' in str(x)).sum()}")
print(results_df)



