import os
import random
import time
from playwright.sync_api import sync_playwright

CUSTOM_TAG = "TenTimes internal Testing/tentimestesting10t112"
PAGE_WAIT = 5

HASH_LOGIN_URL = os.environ.get(
    "TENTIMES_HASH_URL",
    "https://10times.com/?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE=",
)

DESIGNATIONS = ["CEO", "Manager", "Director", "Founder", "Engineer",
                "Marketing", "Sales", "Consultant", "President", "Analyst"]


def wait_page(page, name):
    page.wait_for_load_state("domcontentloaded")
    time.sleep(PAGE_WAIT)
    print(f" {name} opened - waited {PAGE_WAIT} sec")


def get_temp_email_and_otp_mobile():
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

        # --- Hash login ---
        page = context.new_page()
        page.goto(HASH_LOGIN_URL, wait_until="domcontentloaded", timeout=60000)
        wait_page(page, "Hash login URL")

        # --- Event listing page ---
        if page.url.rstrip("/") != "https://10times.com/events":
            page.goto("https://10times.com/events", wait_until="domcontentloaded", timeout=60000)
        wait_page(page, "10times Event listing page")
        print(" Listing URL:", page.url)

        # --- Open the filter menu ---
        menu_btn = page.locator("button.tc-mbar-filter").locator("visible=true").first
        menu_btn.wait_for(state="visible", timeout=15000)
        menu_btn.click()
        print(" Filter menu opened")
        time.sleep(2)

        # --- Open the Designation group ---
        group = page.locator(
            "details.tc-sheet-group",
            has=page.locator("span.tc-sheet-gname", has_text="Designation"),
        ).first
        group.wait_for(state="visible", timeout=15000)

        if group.get_attribute("open") is None:
            group.locator("summary").click()
            print(" Designation filter opened")
            time.sleep(2)

        body = group.locator("div.tc-sheet-groupbody")
        body.wait_for(state="visible", timeout=15000)

        # --- Type a random designation ---
        search_box = body.locator("input[type='search']")
        designation = random.choice(DESIGNATIONS)
        search_box.click()
        search_box.press_sequentially(designation, delay=200)
        print(f" Typed designation: {designation}")

        # --- Wait for suggestions (ul > li > button) ---
        suggestions = body.locator("ul li button")
        try:
            suggestions.first.wait_for(state="visible", timeout=15000)
        except Exception:
            print(f" No suggestions appeared for '{designation}'")
            time.sleep(5)
            browser.close()
            return
        time.sleep(1)  # let the list settle

        count = suggestions.count()
        print(f" Total suggestions: {count}")

        names = suggestions.evaluate_all("els => els.map(e => e.innerText.trim())")
        for n, name in enumerate(names, 1):
            print(f"   {n}. {name}")

        # --- Click a random suggestion ---
        idx = random.randrange(count)
        chosen_name = names[idx]
        print(f"\n Clicking suggestion: {chosen_name}")

        old_url = page.url
        target = suggestions.nth(idx)
        target.scroll_into_view_if_needed()
        target.click()

        # --- Wait for the designation page to open (URL changes) ---
        try:
            page.wait_for_function("old => location.href !== old", arg=old_url, timeout=30000)
        except Exception:
            print(" URL did not change after the click")
        wait_page(page, f"'{chosen_name}' page")

        print(" Opened page URL:", page.url)

        browser.close()
        print(" Browser closed - test finished")


if __name__ == "__main__":
    get_temp_email_and_otp_mobile()