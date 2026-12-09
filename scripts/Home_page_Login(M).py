from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import os
import time

# On GitHub these come from the repo secrets LOGIN_EMAIL / LOGIN_PASSWORD (already passed in the workflow).
# On your Mac set LOGIN_PASSWORD in PyCharm: Run -> Edit Configurations -> Environment variables.
EMAIL = os.environ.get("LOGIN_EMAIL", "Samyak@10times.com")
PASSWORD = os.environ.get("LOGIN_PASSWORD", "Samyak@2512")   # never type the real password in this file
CUSTOM_TAG = "TenTimes internal Testing/tentimestesting10t112"
PAGE_WAIT = 5   # seconds to wait after every page opens, before any action
SHOT_DIR = "logs"   # screenshots go into logs/ so the workflow uploads them with the logs


def wait_page(page, name):
    """Wait for the page to load, then wait PAGE_WAIT seconds before doing anything."""
    page.wait_for_load_state("domcontentloaded")
    time.sleep(PAGE_WAIT)
    print(f" {name} opened - waited {PAGE_WAIT} sec")


def fail(page, file_name, message):
    """Save a screenshot in logs/ and stop the script with a clear message."""
    os.makedirs(SHOT_DIR, exist_ok=True)
    path = os.path.join(SHOT_DIR, file_name)
    page.screenshot(path=path, full_page=True)
    raise Exception(f"{message}\nStill on: {page.url}\nScreenshot: {path}")


def get_temp_email_and_otp_mobile():
    if not PASSWORD:
        raise Exception("LOGIN_PASSWORD is empty. Add it as a GitHub secret (or set it in PyCharm on Mac).")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=800)
        print(" Browser launched")

        device = p.devices["iPhone 13"].copy()

        # (optional) override values SAFELY
        device["viewport"] = {"width": 390, "height": 844}
        device["is_mobile"] = True
        device["has_touch"] = True
        print(" iPhone 13 device settings applied (390x844, mobile, touch)")

        # iPhone user agent + custom tag (site still sees iPhone -> mobile layout)
        device["user_agent"] = device["user_agent"] + " " + CUSTOM_TAG

        context = browser.new_context(
            **device,
            extra_http_headers={"User-Agent": device["user_agent"]},
            locale="en-US",
        )
        print(" Custom User Agent added")

        page = context.new_page()
        print(" New tab opened for Google login")

        # --- Google login ---
        page.goto("https://accounts.google.com/", wait_until="domcontentloaded", timeout=60000)
        wait_page(page, "Google sign-in page")

        email_input = page.locator("#identifierId")
        try:
            email_input.wait_for(state="visible", timeout=30000)
        except PlaywrightTimeoutError:
            fail(page, "mobile_gmail_email_page_failed.png", "Email box not shown on Google sign-in page.")
        email_input.fill(EMAIL)
        print(" Email field filled successfully!")

        page.locator("#identifierNext").click()
        print(" Clicked Next after email")
        wait_page(page, "Password page")
        print(" Current URL:", page.url)

        # Google has 2 password inputs: a hidden one (name="hiddenPassword") and the real one (name="Passwd").
        # IMPORTANT: the name is "Passwd" (not "Password") - do not change it.
        password_input = page.locator("input[name='Passwd']")
        try:
            password_input.wait_for(state="visible", timeout=30000)
        except PlaywrightTimeoutError:
            fail(page, "mobile_gmail_password_page_failed.png",
                 "Password box not shown. Google is showing another screen "
                 "(captcha / 'Verify it's you' / 'browser may not be secure').")
        print(" Password field found")

        password_input.fill(PASSWORD)
        print(" Password field filled successfully!")

        page.locator("#passwordNext").click()
        print(" Clicked Next after password")

        # Wait until Google leaves the sign-in / challenge pages
        try:
            page.wait_for_url(lambda url: "/signin/" not in url, timeout=30000)
        except PlaywrightTimeoutError:
            fail(page, "mobile_gmail_login_failed.png",
                 "Google login did not finish. Google may be asking for 2-step verification.")
        wait_page(page, "Google account")
        print(" Current URL:", page.url)
        print(" Google login successful!")

        # --- Open 10times ---
        # "networkidle" never happens on 10times (ads/analytics keep loading) -> use domcontentloaded
        page2 = context.new_page()
        print(" New tab opened for 10times")

        page2.goto("https://10times.com", wait_until="domcontentloaded", timeout=60000)
        wait_page(page2, "10times Home page")

        # Check that the user agent is applied
        print(" User Agent:", page2.evaluate("navigator.userAgent"))

        # MOBILE menu (hamburger icon: svg.lucide-menu)
        menu_btn = page2.locator("svg.lucide-menu").locator("visible=true").first
        try:
            menu_btn.wait_for(state="visible", timeout=15000)
        except PlaywrightTimeoutError:
            fail(page2, "mobile_menu_failed.png", "Mobile menu (hamburger) icon not found.")
        print(" Mobile menu icon found")

        menu_btn.click()
        print(" Mobile menu opened")
        time.sleep(2)

        login_btn = page2.locator("text=Login").locator("visible=true").first
        try:
            login_btn.wait_for(state="visible", timeout=15000)
        except PlaywrightTimeoutError:
            fail(page2, "mobile_login_button_failed.png", "Login button not found in mobile menu.")
        print(" Login button found in menu")

        login_btn.click()
        print(" Clicked Login")
        wait_page(page2, "Server login page")

        # "Continue with Google" button
        google_login = page2.locator("button:has-text('Continue with Google')").locator("visible=true").first
        try:
            google_login.wait_for(state="visible", timeout=15000)
        except PlaywrightTimeoutError:
            fail(page2, "mobile_google_button_failed.png", "'Continue with Google' button not found.")
        print(" 'Continue with Google' button found")

        # Print every page this tab goes to, so we can see where login stops
        page2.on("framenavigated", lambda f: print(f"   -> {f.url}") if f == page2.main_frame else None)

        google_login.click()
        print(" Clicked 'Continue with Google' - waiting for redirect to Home page")
        time.sleep(PAGE_WAIT)

        # Login takes some seconds, then lands on the Home page by itself.
        # Click only once and wait (up to 60 sec) until the URL no longer has /login.
        try:
            page2.wait_for_url(
                lambda url: "10times.com" in url and "/login" not in url and "accounts.google" not in url,
                timeout=60000,
                wait_until="commit",
            )
        except PlaywrightTimeoutError:
            fail(page2, "mobile_10times_login_failed.png",
                 "Google login did not redirect to the Home page after 60 sec.")
        wait_page(page2, "Home page after login")
        print(" Current URL:", page2.url)
        print(" Login successfully!")

        browser.close()
        print(" Browser closed - test finished")


if __name__ == "__main__":
    get_temp_email_and_otp_mobile()