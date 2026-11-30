from datetime import datetime, timedelta
from pathlib import Path

# =========================
# Global configuration
# =========================

SEARCH_URL = ("https://divar.ir/s/mashhad/laptop-notebook-macbook?recent_ads=1d")

# -1 = process all today's ads; otherwise process only the first N ads.
ADS_LIMIT = 15

# Number of ads to send when running telegram.py directly; -1 sends all.
TELEGRAM_AD_LIMIT = -1

# Ads containing these keywords in their title will be ignored.
EXCLUDED_TITLE_KEYWORDS = ["اقساط", "قسط", "اقساطی", "فسطی", "حراج", "جشنواره", "شرایط"]

BROWSER_EXECUTABLE = "/snap/bin/chromium"

# Search page and ad-detail page retain their previous browser modes.
SEARCH_HEADLESS = True
DETAILS_HEADLESS = True

# Browser window dimensions
VIEWPORT = {"width": 1366, "height": 900}

# Initial wait after opening the search page
SEARCH_INITIAL_WAIT_MS = 5000

# Wait after scrolling the search page
SEARCH_SCROLL_WAIT_MS = 2500

# Wait after clicking the load more button
LOAD_MORE_WAIT_MS = 3000

# Wait after opening an ad details page
DETAIL_PAGE_WAIT_MS = 2000

# Maximum allowed page navigation time
NAVIGATION_TIMEOUT_MS = 60000

# Maximum number of consecutive scrolls with no new ads found
MAX_NO_NEW_ADS = 3

TODAY = datetime.now().strftime("%Y-%m-%d")
YESTERDAY = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

ROOT_DIR = Path(__file__).resolve().parent
ADS_DIR = ROOT_DIR / "ads"
RESULTS_DIR = ROOT_DIR / "results"

TODAY_ADS_FILE = ADS_DIR / f"{TODAY}.json"
YESTERDAY_ADS_FILE = ADS_DIR / f"{YESTERDAY}.json"
ALL_ADS_FILE = ADS_DIR / "all_ads.json"
RESULTS_FILE = RESULTS_DIR / f"{TODAY}.json"
