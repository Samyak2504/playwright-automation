from playwright.sync_api import sync_playwright
import time

HASH_LOGIN_URL = "https://10times.com/registeruser?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE="   # keep only on your Mac


def radar_redirection():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=1000)

        custom_user_agent = "TenTimes internal Testing/tentimestesting10t112"
        context = browser.new_context(
            user_agent=custom_user_agent,
            extra_http_headers={"User-Agent": custom_user_agent}
        )

        # 1. Login with hash
        page = context.new_page()
        page.goto(HASH_LOGIN_URL, wait_until="domcontentloaded", timeout=60000)
        time.sleep(10)
        print(" Login via Hash successfully!")

        # 2. Open Home page in 2nd tab
        page2 = context.new_page()
        page2.goto("https://10times.com", wait_until="domcontentloaded", timeout=60000)
        time.sleep(5)
        print(" Home page opened in 2nd tab")

        # 3. Scroll down to the "See what Radar finds" button
        radar_btn = page2.locator("a[href='/radar']:has-text('See what Radar finds')")
        radar_btn.scroll_into_view_if_needed()
        time.sleep(2)
        print(" Scrolled to 'See what Radar finds' button")

        # 4. Click the button
        radar_btn.click()
        print(" Clicked 'See what Radar finds'")

        # 5. Redirect page opens
        page2.wait_for_url("**/radar**", timeout=30000)
        time.sleep(5)
        print(" Radar page opened")

        # 6. Print redirect page URL
        print(" Redirect page URL:", page2.url)

        browser.close()


if __name__ == "__main__":
    radar_redirection()