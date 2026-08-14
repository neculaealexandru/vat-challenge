import requests

API_KEY = "a8cf94e7-65dd-44a6-8334-02d429558d28".strip()

print("Lungime cheie:", len(API_KEY))
print("Primele 4 caractere:", API_KEY[:4])
print("Ultimele 4 caractere:", API_KEY[-4:])

response = requests.get(
    "https://api.company-information.service.gov.uk/company/08739174",
    auth=(API_KEY, "")
)

print(response.status_code)
print(response.json())

response2 = requests.get(
    "https://api.company-information.service.gov.uk/company/08739174/filing-history",
    auth=(API_KEY, "")
)
print(response2.status_code)
print(response2.json())

doc_metadata_url = "https://document-api.company-information.service.gov.uk/document/wDWxhiQXX2TGar6FoSqZ2AoW-nefOp3thE3cwEdv6oM"

meta = requests.get(doc_metadata_url, auth=(API_KEY, ""))
print(meta.status_code)
print(meta.json())

content_url = "https://document-api.company-information.service.gov.uk/document/wDWxhiQXX2TGar6FoSqZ2AoW-nefOp3thE3cwEdv6oM/content"

doc = requests.get(
    content_url,
    headers={"Accept": "application/xhtml+xml"},
    auth=(API_KEY, "")
)
print(doc.status_code)

with open("data/sample_accounts.html", "w", encoding="utf-8") as f:
    f.write(doc.text)

print("Salvat, lungime:", len(doc.text))

import re
vat_matches = re.findall(r"GB\s?\d{3}\s?\d{4}\s?\d{2}", doc.text)
print("VAT găsit în document:", vat_matches)