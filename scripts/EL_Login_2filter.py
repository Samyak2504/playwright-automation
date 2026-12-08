from playwright.sync_api import sync_playwright
import random


def get_temp_email_and_otp():

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=True,
            slow_mo=1000
        )

        custom_user_agent = "TenTimes internal Testing/tentimestesting10t112"

        context = browser.new_context(
            user_agent=custom_user_agent,
            extra_http_headers={
                "User-Agent": custom_user_agent
            }
        )

        page = context.new_page()

        # Login
        page.goto(
            "https://10times.com/?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE=",
            wait_until="domcontentloaded"
        )

        print("Login page opened successfully!")

        page.wait_for_timeout(10000)

        # Open Events page
        page2 = context.new_page()

        page2.goto(
            "https://10times.com/events",
            wait_until="domcontentloaded"
        )

        page2.locator("details.tc-fgroup").first.wait_for(state="visible")

        print("Event listing page opened successfully!")

        # ----------------------------------
        # OPEN A FILTER BY ITS NAME
        # (not by chevron number - the numbers change after a filter is applied)
        # ----------------------------------

        def open_filter(filter_name):

            filter_group = page2.locator(
                "details.tc-fgroup"
            ).filter(
                has=page2.locator(":scope > summary").get_by_text(filter_name, exact=True)
            ).first

            if filter_group.get_attribute("open") is None:
                filter_group.locator(":scope > summary").click()

            print(f"{filter_name} dropdown opened!")

            return filter_group

        # ----------------------------------
        # PICK A RANDOM VISIBLE OPTION AND CLICK IT
        # ----------------------------------

        def select_random_option(action, filter_name, excluded_name):

            filter_group = open_filter(filter_name)

            # Only the options inside this filter
            options = filter_group.locator(
                f"a.tc-frow[data-ga-action='{action}']"
            )

            options.first.wait_for(state="visible")

            available = []

            for i in range(options.count()):

                option = options.nth(i)

                if not option.is_visible():
                    continue

                name = option.get_attribute("data-ga-label")

                if name and name != excluded_name:
                    available.append(option)

            if not available:
                raise Exception(f"No {filter_name} options found!")

            selected = random.choice(available)
            selected_name = selected.get_attribute("data-ga-label")

            print(f"Selected {filter_name}:", selected_name)

            # The click loads a new page (e.g. /dubai-ae), so wait for it
            with page2.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                selected.click()

            page2.locator("details.tc-fgroup").first.wait_for(state="visible")

            print(f"{filter_name} selected successfully!")

            return selected_name

        # ==================================
        # 1. RANDOM LOCATION SELECTION
        # ==================================

        print("\nOpening Location filter...")

        random_location = select_random_option(
            "Location", "Location", "All Locations"
        )

        page2.wait_for_timeout(3000)

        # ==================================
        # 2. RANDOM CATEGORY SELECTION
        # ==================================

        print("\nOpening Category filter...")

        random_category = select_random_option(
            "Category", "Category", "All Categories"
        )

        page2.wait_for_timeout(5000)

        # ==================================
        # FINAL RESULT
        # ==================================

        print("\n========== FILTER RESULT ==========")
        print("Random Location :", random_location)
        print("Random Category :", random_category)
        print("Final URL       :", page2.url)
        print("===================================")

        browser.close()


if __name__ == "__main__":
    get_temp_email_and_otp()