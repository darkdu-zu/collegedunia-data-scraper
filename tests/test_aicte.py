import requests
import json

url = "https://facilities.aicte-india.org/dashboard/pages/php/approvedinstituteserver.php"
params = {
    "method": "fetchdata",
    "year": "2023-2024",
    "program": "1",
    "level": "1",
    "institutiontype": "1",
    "Women": "1",
    "Minority": "1",
    "state": "Tamil Nadu",
    "course": ""
}
res = requests.get(url, params=params)
try:
    data = res.json()
    print("Found institutes:", len(data))
    if len(data) > 0:
        print(json.dumps(data[0], indent=2))
except Exception as e:
    print("Error parsing json:", e)
    print("Response text:", res.text[:500])
