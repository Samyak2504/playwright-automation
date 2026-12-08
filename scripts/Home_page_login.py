from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import re
import time

EMAIL = "Samyak@10times.com"
PASSWORD = "Samyak@2512"   # type the real password here locally – never save it in a sheet or repo
PAGE_WAIT = 6           # seconds to wait after every page opens, before any action


def wait_page(page, name):
    """Wait for the page to load, then wait PAGE_WAIT seconds before doing anything."""
    page.wait_for_load_state("domcontentloaded")
    time.sleep(PAGE_WAIT)
    print(f" {name} opened - waited {PAGE_WAIT} sec")


def get_temp_email_and_otp():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True, slow_mo=1000)   # real Google Chrome
        custom_user_agent = "TenTimes internal Testing/tentimestesting10t112"
        context = browser.new_context(
            user_agent=custom_user_agent,
            extra_http_headers={"User-Agent": custom_user_agent}
        )

        # ---- Gmail login ----
        page = context.new_page()
        page.goto("https://accounts.google.com/v3/signin/identifier?continue=https%3A%2F%2Fmail.google.com%2Fmail%2Fu%2F0%2F&service=mail&flowName=GlifWebSignIn&flowEntry=ServiceLogin")
        wait_page(page, "Google sign-in page")

        email_input = page.locator('//input[@id="identifierId"]')
        email_input.wait_for(timeout=15000)
        email_input.fill(EMAIL)
        print(" Email field filled successfully!")

        page.locator("#identifierNext").click()
        wait_page(page, "Password page")

        password_input = page.locator("input[type='password']").first
        password_input.wait_for(state="visible", timeout=15000)
        password_input.fill(PASSWORD)
        page.locator("#passwordNext").click()
        print(" Password field filled successfully!")

        try:
            page.wait_for_url(re.compile(r"mail\.google\.com"), timeout=30000)
        except PlaywrightTimeoutError:
            page.screenshot(path="gmail_login_failed.png")
            raise Exception(
                f"Gmail login did not finish. Still on: {page.url}\n"
                "Google may be asking for 2-step verification. See gmail_login_failed.png"
            )
        wait_page(page, "Gmail")
        print(" Gmail login successful!")

        # ---- 10times Home page ----
        page2 = context.new_page()
        page2.goto("https://10times.com", wait_until="domcontentloaded")
        wait_page(page2, "Home page")

        page2.wait_for_timeout(10000)

        page2.locator("//a[normalize-space()='Login']").click()
        wait_page(page2, "Server login page")

        # ---- Continue with Google ----
        google_btn = page2.locator("//button[normalize-space()='Continue with Google']")
        google_btn.wait_for(state="visible")
        # Print every page this tab goes to, and any new tab, so we can see where login stops
        page2.on("framenavigated", lambda f: print(f"   -> {f.url}") if f == page2.main_frame else None)
        context.on("page", lambda new_tab: print(f"   New tab opened: {new_tab.url}"))
        time.sleep(PAGE_WAIT)

        google_btn.click()
        print(" Clicked 'Continue with Google' - waiting for redirect to Home page")
        time.sleep(PAGE_WAIT)

        # The login takes some seconds and then lands on the Home page by itself.
        # Click only once and wait (up to 60 sec) until the URL no longer has /login.
        try:
            page2.wait_for_url(
                lambda url: "10times.com" in url and "/login" not in url and "accounts.google" not in url,
                timeout=60000,
                wait_until="commit",
            )
        except PlaywrightTimeoutError:
            page2.screenshot(path="10times_login_failed.png", full_page=True)
            raise Exception(
                f"Still on: {page2.url} after 60 sec\n"
                "Google login did not redirect to the Home page. See 10times_login_failed.png"
            )
        wait_page(page2, f"Home page after login ({page2.url})")

        me_btn = page2.locator('header button[aria-haspopup="menu"]:has-text("Me")')
        try:
            me_btn.wait_for(state="visible", timeout=30000)
        except PlaywrightTimeoutError:
            page2.screenshot(path="10times_login_failed.png", full_page=True)
            raise Exception(f"On {page2.url} but the 'Me' menu is not shown. See 10times_login_failed.png")
        print(" Login successfully!")

        # ---- Logout ----
        me_btn.click()
        print(" 'Me' menu opened")

        page2.get_by_role("button", name="Logout").click()
        wait_page(page2, "Page after logout")
        print(" Logout successfully!")

        browser.close()


if __name__ == "__main__":
    get_temp_email_and_otp()