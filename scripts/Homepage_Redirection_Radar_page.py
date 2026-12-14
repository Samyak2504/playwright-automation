from playwright.sync_api import sync_playwright
import re
import time

def get_temp_email_and_otp():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=1000)
        custom_user_agent = "TenTimes internal Testing/tentimestesting10t112"
        context = browser.new_context(
            user_agent=custom_user_agent,
            extra_http_headers={"User-Agent": custom_user_agent}
        )

        page = context.new_page()
        page.goto("https://10times.com/registeruser?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE=")
        print(" Open Home page and login via Hash successfully! ")
        time.sleep(10)

        page2 = context.new_page()
        page2.goto("https://10times.com")
        print(" Again Open Home page successfully!")
        time.sleep(2)

        # Click the "See what Radar finds" button and the page redirect to the radar page.
        page2.locator("a:has(span[data-t='home.hero.explore'])").click()
        print("Clicked See what Radar finds button and the page redirect to the radar page.")

        time.sleep(10)

        browser.close()

if __name__ == "__main__":
    get_temp_email_and_otp()
