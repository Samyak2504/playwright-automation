from playwright.sync_api import sync_playwright
import time

CUSTOM_TAG = "TenTimes internal Testing/tentimestesting10t112"
PAGE_WAIT = 5   # seconds to wait after every page opens, before any action
HASH_LOGIN_URL = "https://10times.com/registeruser?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE="   # keep only on your Mac - never push to GitHub

def wait_page(page, name):
    """Wait for the page to load, then wait PAGE_WAIT seconds before doing anything."""
    page.wait_for_load_state("domcontentloaded")
    time.sleep(PAGE_WAIT)
    print(f" {name} opened - waited {PAGE_WAIT} sec")

def get_temp_email_and_otp_mobile():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=800)
        print(" Browser launched")

        device = p.devices["iPhone 13"].copy()

        # (optional) override values SAFELY
        device["viewport"] = {"width": 390, "height": 844}
        device["is_mobile"] = True
        device["has_touch"] = True
        print(" iPhone 13 device settings applied (390x844, mobile, touch)")

        # iPhone user agent + custom tag (site still sees iPhone -> mobile layout)
        device["user_agent"] = device["user_agent"] + " " + CUSTOM_TAG

        context = browser.new_context(
            **device,
            extra_http_headers={"User-Agent": device["user_agent"]}
        )
        print(" Custom User Agent added")

        # --- Hit hash URL -> user gets logged in ---
        page = context.new_page()
        page.goto(HASH_LOGIN_URL, wait_until="domcontentloaded", timeout=60000)
        wait_page(page, "Hash login URL")
        print(" Login via Hash successfully!")
        print(" Current URL:", page.url)

        # --- Open Home page in the same tab (already logged in) ---
        # "networkidle" never happens on 10times (ads/analytics keep loading) -> use domcontentloaded
        if page.url.rstrip("/") != "https://10times.com":
            page.goto("https://10times.com", wait_until="domcontentloaded", timeout=60000)
        wait_page(page, "10times Home page")
        print(" Current URL:", page.url)

        # Check that the user agent is applied
        print(" User Agent:", page.evaluate("navigator.userAgent"))

        # --- MOBILE menu (hamburger icon: svg.lucide-menu) ---
        menu_btn = page.locator("svg.lucide-menu").locator("visible=true").first
        menu_btn.wait_for(state="visible", timeout=15000)
        print(" Mobile menu icon found")

        menu_btn.click()
        print(" Mobile menu opened")
        time.sleep(2)

        # --- Radar button in hamburger menu ---
        radar_link = page.locator("a[href='/radar']").locator("visible=true").first
        radar_link.wait_for(state="visible", timeout=15000)
        print(" 'Radar' button found in menu")

        radar_link.click()
        print(" Clicked 'Radar' - waiting for Radar page")

        # --- Radar page ---
        try:
            page.wait_for_url("**/radar**", timeout=30000)
        except Exception:
            page.screenshot(path="mobile_radar_failed.png", full_page=True)
            raise Exception(
                f"Did not redirect to Radar page. Still on: {page.url}\n"
                "See mobile_radar_failed.png"
            )
        wait_page(page, "Radar page")
        print(" Current URL:", page.url)
        print(" Redirection to Radar page successfully!")

        browser.close()
        print(" Browser closed - test finished")

if __name__ == "__main__":
    get_temp_email_and_otp_mobile()