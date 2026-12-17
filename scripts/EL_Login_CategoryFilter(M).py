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

# Reads every option in the group in one go (much faster than looping with Playwright calls)
EXTRACT_JS = """
(body) => {
    const result = [];
    let section = "Categories";
    let idx = 0;
    for (const el of body.children) {
        const cls = el.className || "";
        if (cls.includes("tc-sheet-opt-head")) {
            section = el.innerText.trim();
        } else if (el.tagName === "A" && el.classList.contains("tc-sheet-opt")) {
            const cnt = el.querySelector(".tc-sheet-opt-cnt");
            const nameEl = el.querySelector("span");
            result.push({
                name: nameEl.innerText.trim(),
                href: el.getAttribute("href"),
                events: cnt ? cnt.innerText.trim() : "-",
                section: section,
                selected: el.classList.contains("on"),
                index: idx,
            });
            idx++;
        }
    }
    return result;
}
"""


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

        # --- Locate the Category group (<details> whose summary says "Category") ---
        category_group = page.locator(
            "details.tc-sheet-group",
            has=page.locator("span.tc-sheet-gname", has_text="Category"),
        ).first
        category_group.wait_for(state="visible", timeout=15000)

        # Open it if it is collapsed
        if category_group.get_attribute("open") is None:
            category_group.locator("summary").click()
            print(" Category filter opened")
            time.sleep(2)

        body = category_group.locator("div.tc-sheet-groupbody")
        body.wait_for(state="visible", timeout=15000)

        # --- Collect all options + section headings (Categories / Related Topics) ---
        all_options = body.evaluate(EXTRACT_JS)

        # --- Print counts ---
        print(f"\n Total Category options: {len(all_options)}")
        sections = {}
        for o in all_options:
            sections.setdefault(o["section"], []).append(o)
        for sec, items in sections.items():
            print(f"   {sec}: {len(items)}")

        print("\n All options:")
        for n, o in enumerate(all_options, 1):
            flag = "(already selected)" if o["selected"] else ""
            print(f"   {n}. [{o['section']}] {o['name']} - {o['events']} events -> {o['href']} {flag}")

        # --- Pick a random option that is not already selected ---
        candidates = [o for o in all_options if not o["selected"]]
        print(f"\n Options available to select: {len(candidates)}")

        chosen = random.choice(candidates)
        print(f" Random category selected: {chosen['name']} ({chosen['section']}) -> {chosen['href']}")

        target = body.locator("a.tc-sheet-opt").nth(chosen["index"])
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