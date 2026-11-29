import pytest
import time
from playwright.sync_api import sync_playwright, expect

# =========================================================
# CONFIGURATION
# =========================================================
BROWSER_NAME = "chromium"

# Update this URL to wherever the provided HTML page is hosted.
# If testing locally, you can use: "file:///path/to/your/tables.html"
TABLES_URL = "https://automation.ebrahimhossain.com.bd/web-tables.html"


# =========================================================
# SETUP FIXTURE
# =========================================================
@pytest.fixture(scope="class")
def setup(request):
    playwright = sync_playwright().start()

    # Launch Browser
    if BROWSER_NAME == "chromium":
        browser = playwright.chromium.launch(
            headless=False,
            slow_mo=300,
            args=["--disable-blink-features=AutomationControlled"]
        )

    elif BROWSER_NAME == "firefox":
        browser = playwright.firefox.launch(
            headless=False
        )

    elif BROWSER_NAME == "webkit":
        browser = playwright.webkit.launch(
            headless=False
        )

    else:
        raise ValueError("Unsupported Browser")

    # Added accept_downloads=True to support the CSV/XLSX export tests
    context = browser.new_context(accept_downloads=True)
    page = context.new_page()

    request.cls.page = page
    request.cls.context = context
    request.cls.browser = browser

    yield

    context.close()
    browser.close()
    playwright.stop()


# =========================================================
# TEST CLASS
# =========================================================
@pytest.mark.usefixtures("setup")
class TestWebTablesLab:

    # =========================================================
    # Fetch Headings Using Loop
    # Extract all column headers from the basic table iteratively
    # =========================================================
    def test_fetch_headings(self):
        self.page.goto(TABLES_URL)

        headers_locator = self.page.locator("#table-basic thead th")
        header_count = headers_locator.count()

        cleaned_headers = []
        for i in range(header_count):
            # Retrieve text for each header individually via nth(i)
            text = headers_locator.nth(i).inner_text().strip()
            cleaned_headers.append(text)

        print(f"\nTable Headings (via loop): {cleaned_headers}")

        # Assertions to ensure headers exist
        assert len(cleaned_headers) == 4
        assert "ID" in cleaned_headers[0]

    # =========================================================
    # Fetch Specific Row Data Using Loop
    # Extract all cell data from a single specific row iteratively
    # =========================================================
    def test_fetch_specific_row(self):
        self.page.goto(TABLES_URL)

        # Target the first row's cells
        cells_locator = self.page.locator("#table-basic tbody tr").nth(0).locator("td")
        cell_count = cells_locator.count()

        first_row_cells = []
        for i in range(cell_count):
            cell_text = cells_locator.nth(i).inner_text().strip()
            first_row_cells.append(cell_text)

        print(f"\nFirst Row Data (via loop): {first_row_cells}")

        assert len(first_row_cells) == 4

    # =========================================================
    # Fetch Column Data Using Loop
    # Extract all values from a specific column by iterating rows
    # =========================================================
    def test_fetch_column_data(self):
        self.page.goto(TABLES_URL)

        rows_locator = self.page.locator("#table-basic tbody tr")
        row_count = rows_locator.count()

        name_column_data = []
        # Loop through all rows to get the text of the 2nd cell (Name)
        for i in range(row_count):
            # .nth(1) refers to the 2nd column (index 1)
            name = rows_locator.nth(i).locator("td").nth(1).inner_text().strip()
            name_column_data.append(name)

        print(f"\nName Column Data (via loop, First 5): {name_column_data[:5]}")

        assert len(name_column_data) == 10

    # =========================================================
    # Fetch Specific Data (Dynamic Search with Loop)
    # Iterate through rows to find a specific cell based on condition
    # =========================================================
    def test_fetch_specific_cell(self):
        self.page.goto(TABLES_URL)

        rows_locator = self.page.locator("#table-basic tbody tr")
        row_count = rows_locator.count()

        target_role = None
        target_name = None

        # Loop through rows to find data conditionally
        for i in range(row_count):
            # Let's say we want to dynamically extract the 5th row (index 4)
            if i == 4:
                cells = rows_locator.nth(i).locator("td")
                target_name = cells.nth(1).inner_text().strip()
                target_role = cells.nth(2).inner_text().strip()
                break  # Exit the loop early once we find what we need

        print(f"\nSpecific Cell Data via Loop (Row 5: Name={target_name}, Role={target_role})")

        expected_roles = ['Admin', 'User', 'Manager', 'Developer', 'Designer']
        assert target_role in expected_roles

    # =========================================================
    # Pagination Search
    # Iterate through pagination until a specific value is found
    # =========================================================
    def test_search_across_pagination(self):
        import re
        self.page.goto(TABLES_URL)

        # The JS script generates 47 rows. We will search for ID "42",
        # which we know exists but is located on page 9.
        target_id = "42"
        is_found = False
        target_row_data = None

        while not is_found:
            # 1. Scan the rows currently visible on this page
            rows_locator = self.page.locator("#table-paginate tbody tr")
            row_count = rows_locator.count()

            for i in range(row_count):
                row = rows_locator.nth(i)
                # Get the text from the first column (ID)
                id_cell_text = row.locator("td").nth(0).inner_text().strip()

                if id_cell_text == target_id:
                    is_found = True
                    # Capture the full text of the row for our log
                    target_row_data = row.inner_text().replace('\t', ' | ')
                    break  # Exit the row loop

            # 2. If found, break out of the pagination loop entirely
            if is_found:
                break

            # 3. If not found, determine the next page and click it
            active_btn = self.page.locator("#paginate-buttons .page-btn.active")
            current_page_num = int(active_btn.inner_text())
            next_page_num = current_page_num + 1

            # Use regex filter to exactly match the page number (e.g., ^2$ to prevent '2' matching '20')
            next_btn = self.page.locator("#paginate-buttons .page-btn").filter(
                has_text=re.compile(rf"^{next_page_num}$"))

            # If there is no next button, we've exhausted all pages
            if next_btn.count() == 0:
                break

            next_btn.click()
            # Wait for the next button to actually become active to ensure table re-render is caught
            expect(next_btn).to_have_class(re.compile(r"active"))

        print(f"\nPagination Search Result: Target ID '{target_id}' found! Row Data: [ {target_row_data} ]")

        # Final Assertion
        assert is_found, f"Expected to find ID {target_id} across all pages, but it was not found."
