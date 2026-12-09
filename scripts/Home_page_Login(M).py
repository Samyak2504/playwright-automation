from playwright.sync_api import sync_playwright
import time

CUSTOM_TAG = "TenTimes internal Testing/tentimestesting10t112"
PAGE_WAIT = 5   # seconds to wait after every page opens, before any action

def wait_page(page, name):
    """Wait for the page to load, then wait PAGE_WAIT seconds before doing anything."""
    page.wait_for_load_state("domcontentloaded")
    time.sleep(PAGE_WAIT)
    print(f" {name} opened - waited {PAGE_WAIT} sec")

def get_temp_email_and_otp_mobile():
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
            extra_http_headers={"User-Agent": device["user_agent"]}
        )
        print(" Custom User Agent added")

        page = context.new_page()
        print(" New tab opened for Google login")

        # --- Google login ---
        page.goto("https://accounts.google.com/", wait_until="domcontentloaded")
        wait_page(page, "Google sign-in page")

        page.locator("#identifierId").fill("Samyak@10times.com")
        print(" Email field filled successfully!")

        page.locator("#identifierNext").click()
        print(" Clicked Next after email")
        wait_page(page, "Password page")

        print(" Current URL:", page.url)

        # Google has 2 password inputs (one hidden) -> take only the visible one
        password_input = page.locator("input[type='password']:visible").first
        try:
            password_input.wait_for(state="visible", timeout=30000)
        except Exception:
            page.screenshot(path="mobile_password_page.png", full_page=True)
            raise Exception(
                f"Password field not shown. Still on: {page.url}\n"
                "Google may be showing a different screen (verify / passkey / 'browser not secure'). "
                "See mobile_password_page.png"
            )
        print(" Password field found")

        password_input.fill("Samyak@2512")   # type the real password here locally only
        print(" Password field filled successfully!")

        page.locator("#passwordNext").click()
        print(" Clicked Next after password")
        wait_page(page, "Gmail / Google account")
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
        menu_btn.wait_for(state="visible", timeout=15000)
        print(" Mobile menu icon found")

        menu_btn.click()
        print(" Mobile menu opened")
        time.sleep(2)

        login_btn = page2.locator("text=Login").locator("visible=true").first
        login_btn.wait_for(state="visible", timeout=15000)
        print(" Login button found in menu")

        login_btn.click()
        print(" Clicked Login")
        wait_page(page2, "Server login page")

        # "Continue with Google" button
        google_login = page2.locator("button:has-text('Continue with Google')").locator("visible=true").first
        google_login.wait_for(state="visible", timeout=15000)
        print(" 'Continue with Google' button found")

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
        except Exception:
            page2.screenshot(path="mobile_10times_login_failed.png", full_page=True)
            raise Exception(
                f"Still on: {page2.url} after 60 sec\n"
                "Google login did not redirect to the Home page. See mobile_10times_login_failed.png"
            )
        wait_page(page2, "Home page after login")
        print(" Current URL:", page2.url)
        print(" Login successfully!")

        browser.close()
        print(" Browser closed - test finished")

if __name__ == "__main__":
    get_temp_email_and_otp_mobile()