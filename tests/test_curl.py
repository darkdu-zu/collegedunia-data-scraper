from curl_cffi import requests

url = "https://collegedunia.com/tamil-nadu-colleges"
response = requests.get(url, impersonate="chrome110")
print("curl_cffi Status:", response.status_code)

if response.status_code == 200:
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(response.text, 'html.parser')
    links = soup.find_all('a', href=True)
    count = 0
    for a in links:
        href = a['href']
        if '/college/' in href or '/university/' in href:
            count += 1
    print(f"Links found: {count}")
else:
    print(response.text[:500])
