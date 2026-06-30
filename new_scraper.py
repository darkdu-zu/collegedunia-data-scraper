import time
import json
import os
import pandas as pd
from bs4 import BeautifulSoup
from curl_cffi import requests

# Target states mapping
TARGET_STATES = {
    "Tamil Nadu": "https://collegedunia.com/tamil-nadu-colleges",
    "Kerala": "https://collegedunia.com/kerala-colleges",
    "Karnataka": "https://collegedunia.com/karnataka-colleges",
    "Andhra Pradesh": "https://collegedunia.com/andhra-pradesh-colleges",
    "Telangana": "https://collegedunia.com/telangana-colleges"
}

PROGRESS_FILE = "scrape_progress.json"
DATA_FILE = "college_data_export.csv"
EXCEL_FILE = "college_data_export.xlsx"

def load_progress():
    """Loads the progress of URLs already scraped."""
    if os.path.exists(PROGRESS_FILE):
        try:
            with open(PROGRESS_FILE, 'r') as f:
                return set(json.load(f))
        except Exception:
            return set()
    return set()

def save_progress(processed_urls):
    """Saves the progress of URLs already scraped."""
    with open(PROGRESS_FILE, 'w') as f:
        json.dump(list(processed_urls), f)

def get_session():
    """Create a session that impersonates a real Chrome browser to bypass Cloudflare."""
    session = requests.Session(impersonate="chrome110")
    session.headers.update({
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    })
    return session

def get_college_urls(session, state_url, max_pages=10):
    """Scrapes the listing pages using pagination to get individual college URLs."""
    college_urls = set()
    print(f"\n[+] Fetching listing for {state_url}...")
    
    for page in range(1, max_pages + 1):
        url = state_url if page == 1 else f"{state_url}?page={page}"
        try:
            response = session.get(url, timeout=15)
            if response.status_code == 404:
                break 
                
            if response.status_code != 200:
                print(f"  -> Got status {response.status_code} on page {page}. Waiting 10s...")
                time.sleep(10)
                continue
                
            soup = BeautifulSoup(response.text, 'html.parser')
            links = soup.find_all('a', href=True)
            
            page_urls_found = 0
            for a in links:
                href = a['href']
                if ('/college/' in href or '/university/' in href) and not href.endswith('reviews') and not href.endswith('placement'):
                    full_url = href if href.startswith('http') else 'https://collegedunia.com' + href
                    college_urls.add(full_url)
                    page_urls_found += 1
            
            print(f"    - Found {page_urls_found} URLs on page {page}")
            time.sleep(3) # Polite delay between listing pages
            
            if page_urls_found == 0:
                break 
                
        except Exception as e:
            print(f"Error fetching page {page} for {state_url}: {e}")
            break
            
    return list(college_urls)

def extract_college_data(session, url, state):
    """Visits a college URL and extracts required fields using JSON-LD."""
    data = {
        "S No": 0,
        "College Name": "N/A",
        "Address": "N/A",
        "State": state,
        "Contact No(s)": "N/A",
        "E-Mail ID": "N/A",
        "Weblink": "N/A"
    }
    
    try:
        response = session.get(url, timeout=15)
        if response.status_code != 200:
            return None # Indicate a block or error
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        scripts = soup.find_all("script", type="application/ld+json")
        for script in scripts:
            try:
                if not script.string: continue
                script_data = json.loads(script.string)
                if isinstance(script_data, dict):
                    script_data = [script_data]
                    
                for item in script_data:
                    if item.get("@type") == "CollegeOrUniversity":
                        if "name" in item:
                            data["College Name"] = item["name"]
                        if "telephone" in item:
                            data["Contact No(s)"] = item["telephone"]
                        if "email" in item:
                            data["E-Mail ID"] = item["email"]
                        if "url" in item:
                            data["Weblink"] = item["url"]
                        if "address" in item and isinstance(item["address"], dict):
                            data["Address"] = item["address"].get("streetAddress", "N/A")
            except Exception:
                pass
                
        if data["College Name"] == "N/A":
            h1 = soup.find('h1')
            if h1:
                data["College Name"] = h1.text.strip()
                
    except Exception as e:
        return None
        
    return data

def save_to_files(all_college_data):
    """Exports the current data to CSV and Excel safely."""
    df = pd.DataFrame(all_college_data)
    # Deduplicate to fix any duplicates from resuming without a fresh JSON state
    df.drop_duplicates(subset=['College Name'], keep='last', inplace=True)
    df['S No'] = range(1, len(df) + 1)
    cols = ['S No'] + [c for c in df.columns if c != 'S No']
    df = df[cols]
    df.to_csv(DATA_FILE, index=False)
    # df.to_excel(EXCEL_FILE, index=False) # Skip excel export on every loop to save CPU, do it at end

def load_existing_data():
    """Loads existing data from CSV if we are resuming."""
    if os.path.exists(DATA_FILE):
        try:
            df = pd.read_csv(DATA_FILE)
            # Remove S No as we regenerate it
            if 'S No' in df.columns:
                df = df.drop('S No', axis=1)
            return df.to_dict('records')
        except Exception:
            return []
    return []

def main():
    session = get_session()
    processed_urls = load_progress()
    all_college_data = load_existing_data()
    
    print(f"Resuming... previously processed {len(processed_urls)} URLs.")
    MAX_PAGES_PER_STATE = 10 
    
    for state, state_url in TARGET_STATES.items():
        college_urls = get_college_urls(session, state_url, max_pages=MAX_PAGES_PER_STATE)
        
        # Filter out already processed URLs
        urls_to_process = [u for u in college_urls if u not in processed_urls]
        print(f"-> Discovered {len(college_urls)} total URLs in {state}. {len(urls_to_process)} remaining to process.")
        
        for i, url in enumerate(urls_to_process):
            res = extract_college_data(session, url, state)
            
            if res is None:
                print(f"[!] Blocked or failed on {url}. Stopping here so you can resume later.")
                save_to_files(all_college_data)
                return # Stop the script entirely, preserving state
                
            if res["College Name"] != "N/A":
                all_college_data.append(res)
                
            processed_urls.add(url)
            
            # Save state and CSV every 10 requests to speed up the loop significantly
            if (i + 1) % 10 == 0:
                save_progress(processed_urls)
                save_to_files(all_college_data)
            
            print(f"   ... [{i+1}/{len(urls_to_process)}] Processed {res['College Name'][:30]} - Added to CSV.")
            
            # POLITE DELAY - Reduced to 1s to make it faster without instantly triggering bans
            time.sleep(1)

        # Ensure we save at the very end of processing a state
        save_progress(processed_urls)
        save_to_files(all_college_data)

    # Final Export to Excel
    if all_college_data:
        df = pd.DataFrame(all_college_data)
        df['S No'] = range(1, len(df) + 1)
        cols = ['S No'] + [c for c in df.columns if c != 'S No']
        df = df[cols]
        df.to_excel(EXCEL_FILE, index=False)
        print(f"\nSUCCESS! Exported data to {EXCEL_FILE} and {DATA_FILE}")

if __name__ == "__main__":
    main()
