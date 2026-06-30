import requests
from bs4 import BeautifulSoup

url = "https://collegedunia.com/tamil-nadu-colleges"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
}
response = requests.get(url, headers=headers)
print("Base Page Status:", response.status_code)

soup = BeautifulSoup(response.text, 'html.parser')
links = soup.find_all('a', href=True)
count = 0
for a in links:
    href = a['href']
    if '/college/' in href or '/university/' in href:
        count += 1
print(f"Base Page Links found: {count}")

# Test pagination
url_page_2 = "https://collegedunia.com/tamil-nadu-colleges?page=2"
response_2 = requests.get(url_page_2, headers=headers)
print("Page 2 Status:", response_2.status_code)

soup2 = BeautifulSoup(response_2.text, 'html.parser')
links2 = soup2.find_all('a', href=True)
count2 = 0
for a in links2:
    href = a['href']
    if '/college/' in href or '/university/' in href:
        count2 += 1
print(f"Page 2 Links found: {count2}")
