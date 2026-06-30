import json
from bs4 import BeautifulSoup
import requests

url = "https://collegedunia.com/college/1265-ethiraj-college-for-women-chennai"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
}
response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.text, 'html.parser')

print("Status:", response.status_code)

scripts = soup.find_all("script", type="application/ld+json")
for idx, script in enumerate(scripts):
    print(f"--- Script {idx} ---")
    try:
        data = json.loads(script.string)
        print(json.dumps(data, indent=2))
    except Exception as e:
        print("Error parsing json:", e)
