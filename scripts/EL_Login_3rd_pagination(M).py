import os
import time
from playwright.sync_api import sync_playwright

CUSTOM_TAG = "TenTimes internal Testing/tentimestesting10t112"
PAGE_WAIT = 5
HOME_URL = "https://10times.com/"
EVENTS_URL = "https://10times.com/events"
TARGET_PAGE = "3"   # change this number to click any other page

HASH_LOGIN_URL = os.environ.get(
    "TENTIMES_HASH_URL",
    "https://10times.com/?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE=",
)


def wait_page(page, name):
    page.wait_for_load_state("domcontentloaded")
    time.sleep(PAGE_WAIT)
    print(f" {name} opened - waited {PAGE_WAIT} sec")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=800)
        print(" Browser launched")

        device = p.devices["iPhone 13"].copy()
        device["viewport"] = {"width": 390, "height": 844}
        device["is_mobile"] = True
        device["has_touch"] = True
        device["user_agent"] = device["user_agent"] + " " + CUSTOM_TAG

        context = browser.new_context(**device)
        print(" iPhone 13 + custom User Agent applied")

        page = context.new_page()

        # 1. Home page
        page.goto(HOME_URL, wait_until="domcontentloaded", timeout=60000)
        wait_page(page, "Home page")
        print(" Home URL:", page.url)

        # 2. Hash URL hit (login)
        page.goto(HASH_LOGIN_URL, wait_until="domcontentloaded", timeout=60000)
        wait_page(page, "Hash login URL")
        print(" Login via Hash done. Current URL:", page.url)

        # 3. Event listing page (no filter applied)
        if page.url.rstrip("/") != EVENTS_URL:
            page.goto(EVENTS_URL, wait_until="domcontentloaded", timeout=60000)
        wait_page(page, "10times Event listing page")
        print(" Listing URL:", page.url)

        # 4. Pagination: click only page 3
        pagination = page.locator("nav.tc-pagination")
        pagination.wait_for(state="visible", timeout=15000)
        pagination.scroll_into_view_if_needed()
        print(" Pagination found")

        page_link = pagination.locator("a.tc-page").get_by_text(TARGET_PAGE, exact=True).first
        page_link.wait_for(state="visible", timeout=15000)
        print(f" Page {TARGET_PAGE} link:", page_link.get_attribute("href"))

        old_url = page.url
        page_link.scroll_into_view_if_needed()
        page_link.click()

        try:
            page.wait_for_function("old => location.href !== old", arg=old_url, timeout=30000)
        except Exception:
            print(" URL did not change after the click")
        wait_page(page, f"Page {TARGET_PAGE}")

        # 5. Print URL
        print(f" Page {TARGET_PAGE} URL:", page.url)

        current = page.locator("nav.tc-pagination span[aria-current='page']")
        if current.count() > 0:
            print(" Current page number:", current.first.inner_text().strip())

        browser.close()
        print(" Browser closed - test finished")


if __name__ == "__main__":
    main()