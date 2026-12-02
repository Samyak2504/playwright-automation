
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import random


def get_temp_email_and_otp():

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False,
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

        page.set_default_timeout(15000)

        # ----------------------------------
        # LOGIN
        # ----------------------------------

        page.goto(
            "https://10times.com/?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE=",
            wait_until="domcontentloaded"
        )

        print("Login successful via Hash!")

        page.wait_for_timeout(10000)

        # ----------------------------------
        # OPEN EVENT LISTING
        # ----------------------------------

        page.goto(
            "https://10times.com/events",
            wait_until="domcontentloaded"
        )

        page.locator("details.tc-fgroup").first.wait_for(
            state="visible"
        )

        print("Event listing page opened successfully!")

        # ----------------------------------
        # COMMON FUNCTION: OPEN FILTER
        # ----------------------------------

        def open_filter(filter_name):

            filter_group = page.locator(
                "details.tc-fgroup"
            ).filter(
                has=page.locator(
                    ":scope > summary"
                ).get_by_text(
                    filter_name,
                    exact=True
                )
            ).first

            # Check whether dropdown is already open
            if filter_group.get_attribute("open") is None:

                print(f"\nOpening {filter_name} filter...")

                filter_group.locator(
                    ":scope > summary"
                ).click()

            else:

                print(f"\n{filter_name} filter is already open!")

            # Wait until dropdown is open
            page.wait_for_function(
                """name => {
                    const groups = [...document.querySelectorAll(
                        'details.tc-fgroup'
                    )];

                    const group = groups.find(g => {
                        const summary = g.querySelector(
                            ':scope > summary'
                        );

                        return summary &&
                            summary.innerText.trim() === name;
                    });

                    return group && group.open;
                }""",
                arg=filter_name
            )

            print(f"{filter_name} dropdown opened!")

            return filter_group

        # ----------------------------------
        # COMMON FUNCTION: RANDOM FILTER
        # ----------------------------------

        def select_random_filter(
            action,
            filter_name,
            excluded_name
        ):

            filter_group = open_filter(filter_name)

            # Only direct options belonging to this filter
            options = filter_group.locator(
                f":scope > div.tc-frows > a.tc-frow[data-ga-action='{action}']"
            )

            # Wait for first visible option
            options.first.wait_for(
                state="visible",
                timeout=15000
            )

            available_options = []

            for i in range(options.count()):

                option = options.nth(i)

                if not option.is_visible():
                    continue

                name = option.get_attribute("data-ga-label")

                if not name:
                    continue

                if name == excluded_name:
                    continue

                available_options.append({
                    "name": name,
                    "locator": option
                })

            if not available_options:

                raise Exception(
                    f"No visible options found for {filter_name}"
                )

            # Select random option
            selected = random.choice(available_options)

            random_name = selected["name"]

            print(
                f"Random {filter_name}: {random_name}"
            )

            # Click selected option and wait for navigation
            with page.expect_navigation(
                wait_until="domcontentloaded",
                timeout=30000
            ):
                selected["locator"].click()

            print(
                f"{filter_name} selected successfully!"
            )

            # Wait for listing page to become available
            page.locator(
                "details.tc-fgroup"
            ).first.wait_for(
                state="visible"
            )

            return random_name

        # ----------------------------------
        # STEP 1: LOCATION
        # ----------------------------------

        random_location = select_random_filter(
            action="Location",
            filter_name="Location",
            excluded_name="All Locations"
        )

        print("\nWaiting 5 seconds after Location...")
        page.wait_for_timeout(5000)

        # ----------------------------------
        # STEP 2: FORMAT
        # ----------------------------------

        random_format = select_random_filter(
            action="Format",
            filter_name="Format",
            excluded_name="All"
        )

        print("\nWaiting 5 seconds after Format...")
        page.wait_for_timeout(5000)

        # ----------------------------------
        # STEP 3: CATEGORY
        # ----------------------------------

        random_category = select_random_filter(
            action="Category",
            filter_name="Category",
            excluded_name="All Categories"
        )

        print("\nWaiting 5 seconds after Category...")
        page.wait_for_timeout(5000)

        # ----------------------------------
        # FINAL RESULT
        # ----------------------------------

        print("\n========== FILTER SUMMARY ==========")

        print(f"Location : {random_location}")
        print(f"Format   : {random_format}")
        print(f"Category : {random_category}")

        print("====================================")

        page.wait_for_timeout(3000)

        browser.close()


if __name__ == "__main__":

    get_temp_email_and_otp()
