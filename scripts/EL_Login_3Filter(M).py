import os
import random
import time
from playwright.sync_api import sync_playwright

CUSTOM_TAG = "TenTimes internal Testing/tentimestesting10t112"
PAGE_WAIT = 5
EVENTS_URL = "https://10times.com/events"

HASH_LOGIN_URL = os.environ.get(
    "TENTIMES_HASH_URL",
    "https://10times.com/?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE=",
)

# Filters are applied one after another, each on the page the previous one opened.
FILTER_ORDER = ["Location", "Category", "Format"]

# Reads all options + section headings (Cities/Countries etc.) in ONE call
EXTRACT_JS = """
(body) => {
    const result = [];
    let section = "General";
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


def open_filter_menu(page, first_filter):
    """First filter: open /events. Later filters: stay on the current (already filtered) page."""
    if first_filter:
        page.goto(EVENTS_URL, wait_until="domcontentloaded", timeout=60000)
        wait_page(page, "10times Event listing page")
    else:
        print(" Continuing on current page:", page.url)

    menu_btn = page.locator("button.tc-mbar-filter").locator("visible=true").first
    menu_btn.wait_for(state="visible", timeout=15000)
    menu_btn.click()
    print(" Filter menu opened")
    time.sleep(2)


def get_group(page, name):
    """Find a filter group. Format has no reliable title match in the HTML we saw,
    so it is found by its 'Trade Shows' option; the others by their heading text."""
    if name == "Format":
        return page.locator(
            "details.tc-sheet-group",
            has=page.locator("a.tc-sheet-opt[href*='tradeshows']"),
        ).first
    return page.locator(
        "details.tc-sheet-group",
        has=page.locator("span.tc-sheet-gname", has_text=name),
    ).first


def open_group(page, name):
    group = get_group(page, name)
    group.wait_for(state="visible", timeout=15000)
    if group.get_attribute("open") is None:
        group.locator("summary").click()
        print(f" {name} filter opened")
        time.sleep(2)
    body = group.locator("div.tc-sheet-groupbody")
    body.wait_for(state="visible", timeout=15000)
    return body


def wait_for_url_change(page, old_url, label):
    try:
        page.wait_for_function("old => location.href !== old", arg=old_url, timeout=30000)
    except Exception:
        print(" URL did not change after the click")
    wait_page(page, f"'{label}' page")


def run_filter(page, name, first_filter):
    open_filter_menu(page, first_filter)
    body = open_group(page, name)

    all_options = body.evaluate(EXTRACT_JS)

    print(f"\n Total {name} options: {len(all_options)}")
    sections = {}
    for o in all_options:
        sections.setdefault(o["section"], []).append(o)
    for sec, items in sections.items():
        print(f"   {sec}: {len(items)}")

    print(f"\n All {name} options:")
    for n, o in enumerate(all_options, 1):
        flag = "(already selected)" if o["selected"] else ""
        print(f"   {n}. [{o['section']}] {o['name']} - {o['events']} events -> {o['href']} {flag}")

    candidates = [o for o in all_options if not o["selected"]]
    print(f"\n Options available to select: {len(candidates)}")
    if not candidates:
        raise RuntimeError(f"No selectable {name} options found")

    chosen = random.choice(candidates)
    print(f" Random {name} selected: {chosen['name']} ({chosen['section']}) -> {chosen['href']}")

    old_url = page.url
    target = body.locator("a.tc-sheet-opt").nth(chosen["index"])
    target.scroll_into_view_if_needed()
    target.click()

    wait_for_url_change(page, old_url, chosen["name"])
    return chosen["name"], page.url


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
        page.goto(HASH_LOGIN_URL, wait_until="domcontentloaded", timeout=60000)
        wait_page(page, "Hash login URL")
        print(" Login via Hash done. Current URL:", page.url)

        results = []
        for i, name in enumerate(FILTER_ORDER):
            print("\n" + "=" * 60)
            print(f" STEP {i + 1}: {name} filter")
            print("=" * 60)
            try:
                selected, url = run_filter(page, name, first_filter=(i == 0))
                print(f"\n STEP {i + 1} DONE -> {name}: '{selected}'")
                print(f" URL after {name} filter: {url}")
                results.append((name, selected, url))
            except Exception as e:
                print(f"\n {name} FAILED: {e}")
                results.append((name, "FAILED", str(e)))
                break  # next filter depends on this one, so stop

        print("\n" + "=" * 60)
        print(" SUMMARY")
        print("=" * 60)
        for name, selected, url in results:
            print(f" {name:12} | {selected:30} | {url}")

        browser.close()
        print("\n Browser closed - test finished")


if __name__ == "__main__":
    main()