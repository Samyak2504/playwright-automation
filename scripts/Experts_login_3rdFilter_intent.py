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
        page.goto("https://accounts.google.com/v3/signin/identifier?continue=https%3A%2F%2Fmail.google.com%2Fmail%2Fu%2F0%2F&dsh=S19276807%3A1760080489828412&emr=1&followup=https%3A%2F%2Fmail.google.com%2Fmail%2Fu%2F0%2F&ifkv=AfYwgwXM93X1KSMmQbIViupG4RT0-W7pozpYpvQXeQ6ge904nOmlBue32q4ctptZlWj86AOXcIdwSQ&osid=1&passive=1209600&service=mail&flowName=GlifWebSignIn&flowEntry=ServiceLogin")
        time.sleep(5)

        # Wait and fill email/phone field
        email_input = page.locator('//input[@id="identifierId"]')
        email_input.wait_for(timeout= 5000)
        email_input.fill("Samyak@10times.com")
        print("  Email field filled successfully!")

        page.locator(".VfPpkd-vQzf8d", has_text="Next").click()
        time.sleep(5)

        page.locator("//input[@aria-label='Enter your password']").fill("Samyak@2512")
        page.locator(".VfPpkd-vQzf8d", has_text="Next").click()
        print("  Password field filled successfully!")
        time.sleep(5)

        page2 = context.new_page()
        page2.goto("https://10times.com/experts")
        page2.get_by_role("button", name="Login").click()
        page2.locator("//div[@data-name='gLogin']").click()
        print("login")
        time.sleep(10)

        #  Use exact XPath to click 1st "London" filter
        locator = page2.locator("//a[normalize-space()='London']")
        locator.first.click()  # Use .first in case of duplicates
        print("Apply 1st filter")

        #  Wait after click
        time.sleep(2)

        #  Use exact XPath to click 2nd  filter
        locator = page2.locator("//a[normalize-space()='Education & Training']")
        locator.first.click()  # Use .first in case of duplicates
        print("Apply 2nd filter")

        #  Wait after click
        time.sleep(2)

        #  Use exact XPath to click 3rd filter
        locator = page2.locator("(//a[normalize-space()='USA'])[1]")
        locator.first.click()  # Use .first in case of duplicates
        print("Apply 3rd filter")

        #  Wait after click
        time.sleep(2)

        page2.locator("(//button[@aria-label='follow'])[1]").click()
        print("Apply 3rd filter then intent")
        time.sleep(30)


        browser.close()

if __name__ == "__main__":
    get_temp_email_and_otp()