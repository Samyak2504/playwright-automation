from playwright.sync_api import sync_playwright
import random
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

        # --- Open 10times Home page (already logged in) ---
        # "networkidle" never happens on 10times (ads/analytics keep loading) -> use domcontentloaded
        if page.url.rstrip("/") != "https://10times.com":
            page.goto("https://10times.com", wait_until="domcontentloaded", timeout=60000)
        wait_page(page, "10times Home page")
        print(" Current URL:", page.url)

        # --- Scroll down to "10times Select" section ---
        select_section = page.locator("section:has(span.badge--select)")
        for _ in range(25):                       # scroll step by step until the section loads
            if select_section.count() > 0:
                break
            page.evaluate("window.scrollBy(0, 800)")
            time.sleep(1)

        if select_section.count() == 0:
            page.screenshot(path="mobile_select_section_failed.png", full_page=True)
            raise Exception("'10times Select' section not found on Home page. See mobile_select_section_failed.png")

        select_section.first.scroll_into_view_if_needed()
        time.sleep(2)
        print(" Scrolled to '10times Select' section")

        # --- Pick any (random) visible event card in this section ---
        event_cards = select_section.first.locator("a[data-ga-action='Featured Event']").locator("visible=true")
        event_cards.first.wait_for(state="visible", timeout=15000)
        total = event_cards.count()
        print(f" {total} event(s) visible in '10times Select'")

        card = event_cards.nth(random.randrange(total))
        event_name = card.get_attribute("data-ga-label")
        event_href = card.get_attribute("href")
        print(f" Selected event: {event_name} ({event_href})")

        # --- Click event -> it opens in a new page (tab) ---
        try:
            with context.expect_page(timeout=15000) as new_page_info:
                card.click()
            event_page = new_page_info.value
            print(" Clicked event - new page opened")
        except Exception:
            # No new tab -> event opened in the same tab
            event_page = page
            print(" Clicked event - opened in the same tab")

        wait_page(event_page, "Event page")
        print(" Event page URL:", event_page.url)

        browser.close()
        print(" Browser closed - test finished")

if __name__ == "__main__":
    get_temp_email_and_otp_mobile()