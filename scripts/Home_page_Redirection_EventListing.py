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

        # Click the Explore link and redirect to the events listing page.
        page2.locator('svg[class="lucide lucide-compass h-[22px] w-[22px]"]').click()

        page2.wait_for_timeout(10000)

        # Print URL only after data is loaded
        print("Current URL:", page2.url)
        print("Clicked Explore and redirected to the events listing page.")


        time.sleep(5)

        browser.close()

if __name__ == "__main__":
    get_temp_email_and_otp()
