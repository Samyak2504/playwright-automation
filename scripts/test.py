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
        page.goto("https://10times.com/?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE=")
        print(" Open Event listing page and login via Hash successfully! ")
        time.sleep(10)

        page2 = context.new_page()
        page2.goto("https://10times.com/events")
        print("  Open Event listing successfully!")

        #  Open dropdown for Format filter
        page2.locator("(//*[name()='svg' and contains(@class,'lucide-chevron-down')])[5]").click()
        print(" Open Format filter dropdown")
        time.sleep(3)

        #  Select a Format via format filter.
        page2.locator("(//span[text()='Trade Shows'])[1]").click()
        print(" Select a Format via format filter")
        time.sleep(10)


        browser.close()

if __name__ == "__main__":
    get_temp_email_and_otp()