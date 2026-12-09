from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import os
import re
import time

# On GitHub these come from the repo secrets LOGIN_EMAIL / LOGIN_PASSWORD (already passed in the workflow).
# On your Mac you can set them in the terminal, or the email falls back to the value below.
EMAIL = os.environ.get("LOGIN_EMAIL", "Samyak@10times.com")
PASSWORD = os.environ.get("LOGIN_PASSWORD", "Samyak@2512")   # never type the real password in this file
CUSTOM_TAG = "TenTimes internal Testing/tentimestesting10t112"
PAGE_WAIT = 6           # seconds to wait after every page opens, before any action
SHOT_DIR = "logs"       # screenshots go into logs/ so the workflow uploads them with the logs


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


def get_temp_email_and_otp():
    if not PASSWORD:
        raise Exception("LOGIN_PASSWORD is empty. Add it as a GitHub secret (or set it in your terminal on Mac).")

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True, slow_mo=1000)   # real Google Chrome

        # Keep Chrome's normal user agent and ADD the custom tag at the end.
        # A user agent with ONLY the custom tag makes Google think this is not a real browser.
        # Headless Chrome also says "HeadlessChrome" -> change it to "Chrome".
        temp = browser.new_page()
        default_ua = temp.evaluate("navigator.userAgent").replace("HeadlessChrome", "Chrome")
        temp.close()
        user_agent = f"{default_ua} {CUSTOM_TAG}"

        context = browser.new_context(
            user_agent=user_agent,
            extra_http_headers={"User-Agent": user_agent},
            viewport={"width": 1366, "height": 768},
            locale="en-US",
        )
        print(" User Agent:", user_agent)

        # ---- Gmail login ----
        page = context.new_page()
        page.goto("https://accounts.google.com/v3/signin/identifier?continue=https%3A%2F%2Fmail.google.com%2Fmail%2Fu%2F0%2F&service=mail&flowName=GlifWebSignIn&flowEntry=ServiceLogin")
        wait_page(page, "Google sign-in page")

        email_input = page.locator("#identifierId")
        email_input.wait_for(timeout=15000)
        email_input.fill(EMAIL)
        print(" Email field filled successfully!")

        page.locator("#identifierNext").click()
        wait_page(page, "Password page")
        print(" Current URL:", page.url)

        # Google has 2 password inputs: a hidden one (name="hiddenPassword") and the real one (name="Passwd").
        # IMPORTANT: the name is "Passwd" (not "Password") - do not change it.
        password_input = page.locator("input[name='Passwd']")
        try:
            password_input.wait_for(state="visible", timeout=30000)
        except PlaywrightTimeoutError:
            fail(page, "gmail_password_page_failed.png",
                 "Password box not shown. Google is showing another screen "
                 "(captcha / 'Verify it's you' / 'browser may not be secure').")
        password_input.fill(PASSWORD)
        print(" Password field filled successfully!")

        page.locator("#passwordNext").click()
        print(" Clicked Next after password")

        try:
            page.wait_for_url(re.compile(r"mail\.google\.com"), timeout=30000)
        except PlaywrightTimeoutError:
            fail(page, "gmail_login_failed.png",
                 "Gmail login did not finish. Google may be asking for 2-step verification.")
        wait_page(page, "Gmail")
        print(" Gmail login successful!")

        # ---- 10times Home page ----
        page2 = context.new_page()
        page2.goto("https://10times.com", wait_until="domcontentloaded", timeout=60000)
        wait_page(page2, "Home page")

        page2.locator("//a[normalize-space()='Login']").click()
        wait_page(page2, "Server login page")

        # ---- Continue with Google ----
        google_btn = page2.locator("//button[normalize-space()='Continue with Google']")
        google_btn.wait_for(state="visible")
        print(" 'Continue with Google' button found")

        # Print every page this tab goes to, and any new tab, so we can see where login stops
        page2.on("framenavigated", lambda f: print(f"   -> {f.url}") if f == page2.main_frame else None)
        context.on("page", lambda new_tab: print(f"   New tab opened: {new_tab.url}"))

        google_btn.click()
        print(" Clicked 'Continue with Google' - waiting for redirect to Home page")
        time.sleep(PAGE_WAIT)

        # Click only once and wait (up to 60 sec) until the URL no longer has /login.
        try:
            page2.wait_for_url(
                lambda url: "10times.com" in url and "/login" not in url and "accounts.google" not in url,
                timeout=60000,
                wait_until="commit",
            )
        except PlaywrightTimeoutError:
            fail(page2, "10times_login_failed.png", "Google login did not redirect to the Home page after 60 sec.")
        wait_page(page2, f"Home page after login ({page2.url})")

        me_btn = page2.locator('header button[aria-haspopup="menu"]:has-text("Me")')
        try:
            me_btn.wait_for(state="visible", timeout=30000)
        except PlaywrightTimeoutError:
            fail(page2, "10times_me_menu_failed.png", "Home page opened but the 'Me' menu is not shown.")
        print(" Login successfully!")

        # ---- Logout ----
        me_btn.click()
        print(" 'Me' menu opened")

        page2.get_by_role("button", name="Logout").click()
        wait_page(page2, "Page after logout")
        print(" Logout successfully!")

        browser.close()
        print(" Browser closed - test finished")


if __name__ == "__main__":
    get_temp_email_and_otp()