import requests
import json

response = requests.get(
    "https://www.contractsfinder.service.gov.uk/Published/Notices/OCDS/Search",
    params={"searchTerm": "21 Six Limited"},
    timeout=30
)

print(response.status_code)
data = response.json()

release = data["releases"][0]
parties = release.get("parties", [])
print(json.dumps(parties, indent=2))