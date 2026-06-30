# Collegedunia Data Scraper 🎓🛡️

A robust, python-based web scraping suite designed to extract comprehensive college and university information from `collegedunia.com`. The project features two scraper implementations: a modern scraper that bypasses Cloudflare protections using browser impersonation, and a legacy scraper that utilizes Selenium WebDriver.

It extracts key details such as **College Name**, **Address**, **State**, **Contact Number(s)**, **E-mail ID**, and **Official Website URL** into structured CSV and Excel formats.

---

## ✨ Features

* **Two Scraper Architectures**:
  * **Modern Scraper (`new_scraper.py`)** *(Recommended)*:
    * Bypasses Cloudflare anti-bot protection using `curl_cffi` to impersonate a real Chrome 110 browser.
    * Parses structured JSON-LD (`application/ld+json`) metadata from college pages for high-accuracy extraction.
    * Handles automatic pagination for state-wise or category-wise listings.
    * Implements stateful resuming—progress is saved in `scrape_progress.json`, allowing the scraper to pick up exactly where it left off if interrupted.
    * Exports data to both **CSV** and **Excel (`.xlsx`)** formats.
  * **Legacy Scraper (`web_scraper.py`)**:
    * Uses Selenium WebDriver to dynamically scroll and load lazy-loaded college listings.
    * Uses BeautifulSoup4 to parse pages and regex/string manipulation to clean contact numbers, websites, and emails.
* **Polite Crawling**: Built-in delays to respect target servers and prevent IP bans.
* **Organized Structure**: Separated source scripts, tests, and data directories.

---

## 📁 Project Structure

```text
collegedunia-data-scraper/
├── data/
│   └── colleges_chennai.csv     # Sample scraped dataset (Chennai Colleges)
├── tests/
│   ├── test_aicte.py            # Test script for AICTE database API
│   ├── test_curl.py             # Test script for curl_cffi connection
│   ├── test_pagination.py       # Test script for verifying listing pagination
│   ├── test_proxy.py            # Utility to test scraping with free proxies
│   └── test_scrape.py           # Test script for parsing JSON-LD from a single college
├── .gitignore                   # Excludes caches, venv, and local output files
├── LICENSE                      # MIT License
├── README.md                    # Project documentation
├── new_scraper.py               # Modern scraper with Cloudflare bypass & state saving
├── requirements.txt             # Python dependencies
├── run_scraper.sh               # Shell script to quickly run the scraper
└── web_scraper.py               # Legacy Selenium-based scraper
```

---

## 🚀 Getting Started

### Prerequisites

* **Python 3.8+**
* **Google Chrome & ChromeDriver** (Only required if running the legacy Selenium scraper)

### 1. Installation & Setup

Clone the repository and set up a virtual environment:

```bash
# Clone the repository
git clone https://github.com/aswinkumar1999/collegedunia_data_scrapper.git
cd collegedunia_data_scrapper

# Create a virtual environment
python3 -m venv venv

# Activate the virtual environment
source venv/bin/activate  # On Windows use: venv\Scripts\activate

# Install the dependencies
pip install -r requirements.txt
```

### 2. (Optional) Setup for Legacy Selenium Scraper

If you plan to use `web_scraper.py`, you must have Google Chrome and its matching `chromedriver` installed.

For Ubuntu/Debian:
```bash
# Install Chrome dependencies
sudo apt-get update
sudo apt-get install -y libxss1 libappindicator1 libindicator7

# Download and install Google Chrome
wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo apt install ./google-chrome*.deb

# Download ChromeDriver matching your Chrome version from:
# http://chromedriver.chromium.org/downloads
# Move chromedriver to /usr/bin and make it executable:
sudo mv chromedriver /usr/bin/
sudo chmod +x /usr/bin/chromedriver
```

---

## 🛠️ Usage

### Option A: Modern Scraper (Recommended)

The modern scraper (`new_scraper.py`) is pre-configured to scrape colleges from Southern Indian states (Tamil Nadu, Kerala, Karnataka, Andhra Pradesh, and Telangana). 

1. **Configure Target States**:
   Open `new_scraper.py` and modify the `TARGET_STATES` dictionary to point to the URL paths you want to scrape:
   ```python
   TARGET_STATES = {
       "Tamil Nadu": "https://collegedunia.com/tamil-nadu-colleges",
       "Kerala": "https://collegedunia.com/kerala-colleges"
   }
   ```
2. **Run the Scraper**:
   ```bash
   python new_scraper.py
   # OR use the helper script
   chmod +x run_scraper.sh
   ./run_scraper.sh
   ```
3. **Outputs**:
   * Scraped data is exported to `college_data_export.csv` and `college_data_export.xlsx`.
   * Current progress is saved to `scrape_progress.json`. If the scraper is stopped or gets blocked, simply run the command again to resume.

---

### Option B: Legacy Selenium Scraper

The legacy scraper (`web_scraper.py`) uses a browser window in headless mode to scroll through the dynamic pages.

1. **Configure Target URLs**:
   Open `web_scraper.py` and update the `urls` list and the `state` name:
   ```python
   urls = ["https://collegedunia.com/education/visakhapatnam-colleges"]
   state = "Andhra Pradesh"
   no_of_pagedowns = 100  # Number of times to scroll down to load colleges
   ```
2. **Run the Scraper**:
   ```bash
   python web_scraper.py
   ```
3. **Outputs**:
   * Saves the output file (e.g., `visakhapatnam-colleges.csv`) to your desktop.

---

## 🧪 Running Tests

A suite of test scripts is provided in the `tests/` directory to help debug connection issues or test parsing logic before running the full scraper:

* **Test single page parsing**:
  ```bash
  python tests/test_scrape.py
  ```
* **Test connection / Cloudflare bypass**:
  ```bash
  python tests/test_curl.py
  ```
* **Test proxy rotation**:
  ```bash
  python tests/test_proxy.py
  ```
* **Test listing pagination**:
  ```bash
  python tests/test_pagination.py
  ```

---

## ⚖️ Disclaimer & Ethical Scraping

This project was created for educational purposes and data analysis. When using this scraper:
* **Polite Delays**: Keep the `time.sleep()` delays active between requests to prevent overloading the website's servers.
* **Terms of Service**: Be mindful of the website's Terms of Service regarding automated data collection.
* **Data Accuracy**: Web structures change over time. If the website updates its HTML or JSON-LD structure, the scraper might require updates. Manual verification of the scraped data is recommended.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
