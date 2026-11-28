import os
import time
from pypdf import PdfReader
import pytest
from playwright.sync_api import sync_playwright, expect

#Step 1: Choose Browser / Supported browser
SUPPORTED_BROWSERS = ["chromium", "firefox", "webkit"]

# Step 2: Define the browser
BROWSER_NAME = "chromium"

#Step 3: URL
URL = "https://the-internet.herokuapp.com/download"
# FILE_NAME = "Agrosuccour_Hibiscus_Ginger_Supplier_Contacts_Nigeria.pdf"
FILE_NAME = "sample.pdf"
#Step 4: Setup + Teardown

@pytest.fixture(scope="class")
def setup(request):
    print(f"Starting {BROWSER_NAME} browser....")

    # Step 5: Start Playwright
    playwright = sync_playwright().start()
    # playwright.selectors.set_test_id_attribute("data-test-id")

    #Step 6: Launch the browser
    if BROWSER_NAME == "chromium":
        browser = playwright.chromium.launch(
            headless=False,
            args=["--disable-blink-features=AutomationControlled"],
        )
    elif BROWSER_NAME == "firefox":
        browser = playwright.firefox.launch(headless=False)
    elif BROWSER_NAME == "webkit":
        browser = playwright.webkit.launch(headless=False)
    else:
        raise ValueError(f"Browser {BROWSER_NAME} is not supported.")

    # Step 7: create browser context
    context = browser.new_context()

    #Step 8: Create a new page
    page = context.new_page()
    # Viewport - Screen Size
    page.set_viewport_size({"width": 1920, "height": 1080})

    #Step 9: Open the URL
    page.goto(URL)
    time.sleep(5)

    request.cls.page = page

    # YIELD = Tests Run Here.....
    yield

    # Teardown
    context.close()
    browser.close()
    playwright.stop()


@pytest.mark.usefixtures("setup")
class TestFileDownload:
    def test_file_download(self):
        page = self.page
        download_folder = "downloads"
        os.makedirs(download_folder, exist_ok=True)
        file_path = os.path.join(download_folder, FILE_NAME)

        if os.path.exists(file_path):
            os.remove(file_path)

        with page.expect_download() as download_info:
            page.locator(f"a[href$='{FILE_NAME}']").click()

        download = download_info.value
        download.save_as(file_path)

        print(f"Downloaded file {FILE_NAME} in {download_folder}")

        reader = PdfReader(file_path)
        pdf_text = ""

        for pdf_page in reader.pages:
            text = pdf_page.extract_text()
            if text:
                pdf_text += text

        print("============PDF CONTENT=============")
        print(pdf_text)

        # assert "Ayiras Global Export Limited" in pdf_text
        assert "sample" in pdf_text

        os.remove(file_path)