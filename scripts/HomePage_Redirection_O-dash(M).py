from playwright.sync_api import sync_playwright
import random
import time

CUSTOM_TAG = "TenTimes internal Testing/tentimestesting10t112"
PAGE_WAIT = 5   # seconds to wait after every page opens, before any action
HASH_LOGIN_URL = "https://10times.com/registeruser?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE="   # keep only on your Mac - never push to GitHub
HOME_URL = "https://10times.com"

def wait_page(page, name):
    """Wait for the page to load, then wait PAGE_WAIT seconds before doing anything."""
    page.wait_for_load_state("domcontentloaded")
    time.sleep(PAGE_WAIT)
    print(f" {name} opened - waited {PAGE_WAIT} sec")

def scroll_until_found(page, locator, section_name, screenshot_name):
    """Scroll down step by step until the locator appears on the page."""
    for _ in range(30):
        if locator.count() > 0:
            break
        page.evaluate("window.scrollBy(0, 800)")
        time.sleep(1)

    if locator.count() == 0:
        page.screenshot(path=screenshot_name, full_page=True)
        raise Exception(f"'{section_name}' section not found on Home page. See {screenshot_name}")

    locator.first.scroll_into_view_if_needed()
    time.sleep(2)
    print(f" Scrolled to '{section_name}' section")

def click_and_get_page(context, page, element, name):
    """Click the element. If it opens a new tab, return that tab, otherwise the same tab."""
    try:
        with context.expect_page(timeout=15000) as new_page_info:
            element.click()
        new_page = new_page_info.value
        print(f" Clicked {name} - new page opened")
    except Exception:
        new_page = page
        print(f" Clicked {name} - opened in the same tab")
    return new_page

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
        if page.url.rstrip("/") != HOME_URL:
            page.goto(HOME_URL, wait_until="domcontentloaded", timeout=60000)
        wait_page(page, "10times Home page")
        print(" Current URL:", page.url)

        # =====================================================
        # "Ready to list your event?" (O-dash) -> click random button
        # =====================================================
        odash_buttons = page.locator("section[aria-labelledby='organizer-cta-heading'] a")
        scroll_until_found(page, odash_buttons, "Ready to list your event? (O-dash)", "mobile_odash_section_failed.png")

        visible_odash = odash_buttons.locator("visible=true")
        visible_odash.first.wait_for(state="visible", timeout=15000)
        total = visible_odash.count()
        print(f" {total} button(s) visible in O-dash block")   # List your event / Book a demo

        odash_btn = visible_odash.nth(random.randrange(total))
        btn_name = odash_btn.inner_text().strip()
        print(f" Selected button: {btn_name} ({odash_btn.get_attribute('href')})")

        odash_page = click_and_get_page(context, page, odash_btn, f"'{btn_name}' button")
        wait_page(odash_page, f"{btn_name} page")
        print(f" {btn_name} page URL:", odash_page.url)

        browser.close()
        print(" Browser closed - test finished")

if __name__ == "__main__":
    get_temp_email_and_otp_mobile()