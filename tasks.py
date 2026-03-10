from robocorp import browser
from robocorp.tasks import task
from RPA.HTTP import HTTP
from RPA.Tables import Tables
from RPA.PDF import PDF
from RPA.Archive import Archive


@task
def order_robots_from_RobotSpareBin():

    open_robot_order_website()
    orders = get_orders()

    for order in orders:
        close_annoying_modal()
        fill_the_form(order)
        preview_robot()
        submit_order()

        pdf_file = store_receipt_as_pdf(order["Order number"])
        screenshot = screenshot_robot(order["Order number"])

        embed_screenshot_to_receipt(screenshot, pdf_file)

        order_another_robot()

    archive_receipts()
def open_robot_order_website():
    
    browser.configure(headless=False)
    browser.goto("https://robotsparebinindustries.com/#/robot-order")

def close_annoying_modal():

    page = browser.page()

    modal = page.locator("text=OK")

    if modal.is_visible():
        modal.click()


def get_orders():
    http = HTTP()
    http.download(
        url="https://robotsparebinindustries.com/orders.csv",
        target_file="orders.csv",
        overwrite=True
    )

    tables = Tables()
    return tables.read_table_from_csv("orders.csv")


def fill_the_form(order):

    page = browser.page()

    page.wait_for_selector("#head")

    page.select_option("#head", order["Head"])

    page.click(f"input[name='body'][value='{order['Body']}']")

    page.fill(
        "input[placeholder='Enter the part number for the legs']",
        str(order["Legs"])
    )

    page.fill("#address", order["Address"])


def preview_robot():
    page = browser.page()
    page.click("#preview")


def submit_order():
    page = browser.page()

    while True:

        page.click("#order")

        # IF there is an error message, try again   
        if page.locator(".alert-danger").is_visible():
            continue

        # if there is a receipt, the order was successful, break the loop
    
        if page.locator("#receipt").is_visible():
            break
def store_receipt_as_pdf(order_number):

    page = browser.page()

    page.wait_for_selector("#receipt")

    receipt_html = page.locator("#receipt").inner_html()

    receipt_html = f"<html><body>{receipt_html}</body></html>"

    pdf = PDF()

    pdf_path = f"output/receipt_{order_number}.pdf"

    pdf.html_to_pdf(receipt_html, pdf_path)

    return pdf_path
def screenshot_robot(order_number):

    page = browser.page()

    screenshot_path = f"output/robot_{order_number}.png"

    page.locator("#robot-preview-image").screenshot(path=screenshot_path)

    return screenshot_path
def embed_screenshot_to_receipt(screenshot, pdf_file):

    pdf = PDF()

    pdf.add_files_to_pdf(
        files=[screenshot],
        target_document=pdf_file,
        append=True
    )
def order_another_robot():
    page = browser.page()
    page.click("#order-another")
    
def archive_receipts():

    archive = Archive()

    archive.archive_folder_with_zip(
        folder="output",
        archive_name="output/receipts.zip"
    )