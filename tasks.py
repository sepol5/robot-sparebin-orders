from robocorp.tasks import task
from robocorp import browser

from RPA.HTTP import HTTP
from RPA.Tables import Tables
from RPA.Excel.Files import Files

from RPA.PDF import PDF

from RPA.Archive import Archive



@task
def minimal_task():
    """
    Orders robots from RobotSpareBin Industries Inc.
    Saves the order HTML receipt as a PDF file.
    Saves the screenshot of the ordered robot.
    Embeds the screenshot of the robot to the PDF receipt.
    Creates ZIP archive of the receipts and the images.
    """


@task
def order_robots_from_RobotSpareBin():
    browser.configure(
        slowmo=100,
    )
    open_the_intranet_website()
    log_in()
    open_robot_order_website()


def open_the_intranet_website():
    """Navigates to the given URL"""
    browser.goto(" https://robotsparebinindustries.com/")

def log_in():
    """ Fills in the login form and clicks the 'Log in' button """
    page = browser.page()
    page.fill("#username", "maria")
    page.fill("#password", "thoushallnotpass")
    page.click("button:text('Log in')")

def open_robot_order_website():
    # TODO: Implement your function here
    #page = browser.goto("https://robotsparebinindustries.com/#/robot-order")
    page = browser.page()
    page.click("a[href='#/robot-order']")
    orders = get_orders()
    for row in orders:
        print(row)
    close_annoying_modal()
    fill_the_form(orders)



def get_orders():
    http = HTTP()
    http.download(url="https://robotsparebinindustries.com/orders.csv", overwrite=True)

    csv = Tables()
    orders = csv.read_table_from_csv("orders.csv")

    return orders

def close_annoying_modal():
    page = browser.page()
    close_pop_up =page.locator("div.modal-content button", has_text="Ok")
    close_pop_up.click()

def fill_the_form(orders):
    page = browser.page()
    for order in orders:
        page.select_option("#head", str(order["Head"]))
        page.click('div.stacked input[name="body"][value="' + str(order["Body"]) + '"]')
        page.fill('input[placeholder="Enter the part number for the legs"]', str(order["Legs"]))
        page.fill("#address", order["Address"])
        page.click("#preview")

        submit_order(page)

        pdf_file = store_receipt_as_pdf(order["Order number"])
        screenshot = screenshot_robot(order["Order number"])

        embed_screenshot_to_receipt(screenshot, pdf_file)

        page.click("#order-another")
        close_annoying_modal()
    
    archive_receipts()

        #page.click('button[id="order"]')

def submit_order(page):
     while True:
         page.click("#order")
         page.wait_for_timeout(1000)  # 1 second
         if page.locator(".alert.alert-danger").is_visible():
            print("Order failed, retrying...")
            continue
         else:
            print("Order submitted successfully!")
            break
         

def store_receipt_as_pdf(order_number):
    page = browser.page()
    recipient_results_html = page.locator("#receipt").inner_html()

    pdf = PDF()
    path = "output/pdf/pdf_"+ order_number+ ".pdf"
    pdf.html_to_pdf(recipient_results_html, path)
    
    return path


def screenshot_robot(order_number):
    page = browser.page()
    png_path = "output/images/robot_"+order_number+".png"
    element = page.locator("#robot-preview-image")
    element.screenshot(path=png_path)
    return png_path

def embed_screenshot_to_receipt(screenshot, pdf_file):
    pdf = PDF()
    pdf.add_watermark_image_to_pdf(
        image_path=screenshot,
        source_path = pdf_file,
        output_path = pdf_file,
        coverage=0.3
    )


def archive_receipts():
    lib = Archive()
    lib.archive_folder_with_zip('./output/pdf', 'myrobots.zip')