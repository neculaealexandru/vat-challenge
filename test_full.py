import requests
import re

API_KEY = "a8cf94e7-65dd-44a6-8334-02d429558d28".strip()
COMPANY_NUMBER = "10927715"

print("Cer filing history...")
filings = requests.get(
    f"https://api.company-information.service.gov.uk/company/{COMPANY_NUMBER}/filing-history",
    params={"category": "accounts", "items_per_page": 25},
    auth=(API_KEY, ""),
    timeout=30
).json()

print("Total conturi găsite:", filings.get("total_count", 0))

if not filings["items"]:
    print("Nicio înregistrare de tip 'accounts' găsită pentru firma asta.")
else:
    latest = filings["items"][0]
    print("Ultimele conturi:", latest["date"], latest["description"])

    doc_url = latest["links"]["document_metadata"]
    print("Cer document metadata...")
    meta = requests.get(doc_url, auth=(API_KEY, ""), timeout=30).json()
    print("Formate disponibile:", meta["resources"].keys())

    content_url = meta["links"]["document"]
    print("Descarc conținutul...")
    doc = requests.get(
        content_url,
        headers={"Accept": "application/pdf"},
        auth=(API_KEY, ""),
        timeout=30
    )
    print("Descărcat, status:", doc.status_code)

    with open("data/full_accounts_test.pdf", "wb") as f:
        f.write(doc.content)

    print("PDF salvat.")

    vat_matches = re.findall(r"GB\s?\d{3}\s?\d{4}\s?\d{2}", doc.text)
    print("VAT găsit:", vat_matches)

    vat_mentions = re.findall(r".{40}[Vv]alue [Aa]dded [Tt]ax.{40}", doc.text)
    print("Mențiuni VAT în text:", vat_mentions[:3])