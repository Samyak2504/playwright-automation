import os
import random
import time
from playwright.sync_api import sync_playwright

CUSTOM_TAG = "TenTimes internal Testing/tentimestesting10t112"
PAGE_WAIT = 5  # seconds to wait after every page opens, before any action

HASH_LOGIN_URL = os.environ.get(
    "TENTIMES_HASH_URL",
    "https://10times.com/?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE=",
)


def wait_page(page, name):
    page.wait_for_load_state("domcontentloaded")
    time.sleep(PAGE_WAIT)
    print(f" {name} opened - waited {PAGE_WAIT} sec")


def get_temp_email_and_otp_mobile():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=800)
        print(" Browser launched")

        device = p.devices["iPhone 13"].copy()
        device["viewport"] = {"width": 390, "height": 844}
        device["is_mobile"] = True
        device["has_touch"] = True
        device["user_agent"] = device["user_agent"] + " " + CUSTOM_TAG

        context = browser.new_context(**device)
        print(" iPhone 13 + custom User Agent applied")

        # --- Hash login ---
        page = context.new_page()
        page.goto(HASH_LOGIN_URL, wait_until="domcontentloaded", timeout=60000)
        wait_page(page, "Hash login URL")
        print(" Current URL:", page.url)

        # --- Event listing page ---
        if page.url.rstrip("/") != "https://10times.com/events":
            page.goto("https://10times.com/events", wait_until="domcontentloaded", timeout=60000)
        wait_page(page, "10times Event listing page")
        print(" User Agent:", page.evaluate("navigator.userAgent"))

        # --- Open the filter menu ---
        menu_btn = page.locator("button.tc-mbar-filter").locator("visible=true").first
        menu_btn.wait_for(state="visible", timeout=15000)
        print(" Filter menu icon found")
        menu_btn.click()
        print(" Filter menu opened")
        time.sleep(2)

        # --- Locate the Format group (the group body that contains the Trade Shows link) ---
        format_group = page.locator(
            "div.tc-sheet-groupbody",
            has=page.locator("a.tc-sheet-opt[href='/tradeshows']"),
        ).first

        # If the Format group is collapsed, click its header to open it
        if not format_group.is_visible():
            page.get_by_text("Format", exact=True).locator("visible=true").first.click()
            print(" Format filter opened")
            time.sleep(2)
        format_group.wait_for(state="visible", timeout=15000)

        # --- Count all options in the Format filter ---
        options = format_group.locator("a.tc-sheet-opt")
        total = options.count()
        print(f"\n Total Format options: {total}")

        all_options = []
        for i in range(total):
            opt = options.nth(i)
            name = opt.inner_text().strip()
            href = opt.get_attribute("href")
            is_selected = "on" in (opt.get_attribute("class") or "").split()
            all_options.append({"name": name, "href": href, "selected": is_selected})
            print(f"   {i + 1}. {name}  ->  {href}  {'(already selected)' if is_selected else ''}")

        # --- Pick a random option that is not already selected ---
        candidates = [i for i, o in enumerate(all_options) if not o["selected"]]
        print(f"\n Options available to select: {len(candidates)}")

        idx = random.choice(candidates)
        chosen = all_options[idx]
        print(f" Random option selected: {chosen['name']} ({chosen['href']})")

        target = options.nth(idx)
        target.scroll_into_view_if_needed()
        target.click()

        # --- Wait for the new page to open ---
        page.wait_for_url(f"**{chosen['href']}*", timeout=30000)
        wait_page(page, f"'{chosen['name']}' listing page")

        print(" Opened page URL:", page.url)

        browser.close()
        print(" Browser closed - test finished")


if __name__ == "__main__":
    get_temp_email_and_otp_mobile()