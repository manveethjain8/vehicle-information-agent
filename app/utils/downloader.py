import requests
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright


class SmartDownloader:

    def __init__(self):

        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent":
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9"
        })

        # sites known to block requests
        self.hard_sites = {
            "motor1.com",
            "carscoops.com",
        }

    # -------------------------
    # PUBLIC METHOD
    # -------------------------
    def download(self, url: str) -> str:

        domain = urlparse(url).netloc

        try:
            html = self._download_requests(url)

            if self._is_blocked(html) or domain in self.hard_sites:
                raise Exception("Blocked")

            return html

        except Exception:
            print("⚠ Falling back to Playwright:", url)
            return self._download_playwright(url)

    # -------------------------
    # FAST METHOD
    # -------------------------
    def _download_requests(self, url: str) -> str:

        response = self.session.get(url, timeout=15)

        if response.status_code != 200:
            raise Exception("Bad response")

        return response.text

    # -------------------------
    # BLOCK DETECTION
    # -------------------------
    def _is_blocked(self, html: str) -> bool:

        if not html:
            return True

        html_lower = html.lower()

        block_signals = [
            "cf-browser-verification",
            "just a moment",
            "enable javascript",
            "access denied"
        ]

        return any(signal in html_lower for signal in block_signals) or len(html) < 50000

    # -------------------------
    # BROWSER FALLBACK
    # -------------------------
    def _download_playwright(self, url: str) -> str:

        with sync_playwright() as p:

            browser = p.chromium.launch(headless=True)

            page = browser.new_page()

            page.goto(url, wait_until="networkidle")

            html = page.content()

            browser.close()

            return html