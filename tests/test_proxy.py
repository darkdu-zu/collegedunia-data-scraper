import requests
from curl_cffi import requests as cffi_requests
import random

def get_free_proxies():
    print("Fetching free proxies...")
    url = "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=5000&country=all&ssl=all&anonymity=all"
    try:
        res = requests.get(url)
        proxies = res.text.strip().split('\r\n')
        print(f"Found {len(proxies)} proxies.")
        return proxies
    except Exception as e:
        print("Failed to get proxies:", e)
        return []

proxies = get_free_proxies()
random.shuffle(proxies)

url = "https://collegedunia.com/tamil-nadu-colleges"
for p in proxies[:10]:
    print(f"Testing proxy {p}...")
    proxy_dict = {"http": f"http://{p}", "https": f"http://{p}"}
    try:
        # Using curl_cffi with proxy
        res = cffi_requests.get(url, impersonate="chrome110", proxies=proxy_dict, timeout=10)
        print(f"Success with {p}! Status: {res.status_code}")
        if res.status_code == 200:
            break
    except Exception as e:
        print(f"Failed with {p}")
