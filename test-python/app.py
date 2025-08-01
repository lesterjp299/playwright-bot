import asyncio
from playwright.async_api import async_playwright, Page, expect
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Define the request body model using Pydantic
class TicketSubmissionRequest(BaseModel):
    category: str
    subcategory: str | None = None  # Optional field
    location: str | None = None      # Optional field
    subject: str
    description: str

app = FastAPI(
    title="Ticket Submission Automation API",
    description="API to automate ticket submission using Playwright.",
    version="1.0.0"
)

async def submit_ticket_automation(
    category: str,
    subcategory: str | None,
    location: str | None,
    subject: str,
    description: str
):
    """
    Automates the ticket submission process on the MantaiDesk website.
    """
    logger.info("Starting the ticket submission automation...")

    website_url = "https://mantaidesk.sunway.edu.my/"
    helpdesk_cases_url = "https://mantaidesk.sunway.edu.my/index.php?module=helpdesk&cat=create_ticket"
    username = "dts01"
    password = "ItsSunny2D@y"

    async with async_playwright() as p:
        # Run in headless mode for server deployments, set to False for debugging
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await browser.new_page() # Changed from context.new_page() to browser.new_page() to ensure proper context handling

        try:
            logger.info(f"Navigating to {website_url}...")
            await page.goto(website_url, wait_until='networkidle')
            logger.info("Page loaded.")

            # --- Login Steps ---
            logger.info("Attempting to log in...")
            username_input = page.locator('input[type="text"]').first
            password_input = page.locator('input[type="password"]').first
            login_button = page.locator('input[type="submit"][value="Login"]')

            await expect(username_input).to_be_visible()
            await expect(username_input).to_be_enabled()
            await username_input.fill(username)
            logger.info("Username entered.")

            await expect(password_input).to_be_visible()
            await expect(password_input).to_be_enabled()
            await password_input.fill(password)
            logger.info("Password entered.")

            await expect(login_button).to_be_visible()
            await expect(login_button).to_be_enabled()
            await login_button.click()
            logger.info("Login button clicked. Waiting for navigation after login...")

            await page.wait_for_load_state('networkidle')
            logger.info("Login process completed.")

            # --- Directly navigate to Helpdesk Cases URL ---
            logger.info(f"Directly navigating to Helpdesk Cases URL: {helpdesk_cases_url}...")
            await page.goto(helpdesk_cases_url, wait_until='networkidle')
            logger.info("Navigated to Helpdesk Cases page.")

            # --- Select Category ---
            category_dropdown = page.locator("select").filter(has_text="--==Select Category==--").first
            await expect(category_dropdown).to_be_visible()
            await expect(category_dropdown).to_be_enabled()

            logger.info(f"Selecting category: '{category}'...")
            await category_dropdown.select_option(label=category)
            logger.info("Category selected.")

            # --- Handle Sub-Category (if provided) ---
            if subcategory:
                await page.wait_for_timeout(2000) # Wait for sub-category to populate
                sub_category_dropdown = page.locator("select[name='sub_category_id']")
                try:
                    await expect(sub_category_dropdown).to_be_visible(timeout=5000)
                    await expect(sub_category_dropdown).to_be_enabled()
                    logger.info(f"Selecting sub-category: '{subcategory}'...")
                    await sub_category_dropdown.select_option(label=subcategory)
                    logger.info("Sub-category selected.")
                except Exception as e:
                    logger.warning(f"Could not select sub-category '{subcategory}'. It might not be available or the dropdown did not appear. Error: {e}")
                    # Optionally, you could try to select the first available valid option here
            else:
                logger.info("No sub-category provided, skipping selection.")

            # --- Select Location/Department (if provided) ---
            if location:
                await page.wait_for_timeout(1000) # Wait for location dropdown to be ready
                location_dropdown = page.locator("select[name*='location'], select[name*='department'], select[name*='dept']").first
                try:
                    await expect(location_dropdown).to_be_visible(timeout=5000)
                    await expect(location_dropdown).to_be_enabled()
                    logger.info(f"Selecting location/department: '{location}'...")
                    await location_dropdown.select_option(label=location)
                    logger.info("Location/Department selected.")
                except Exception as e:
                    logger.warning(f"Could not select location/department '{location}'. It might not be available or the dropdown did not appear. Error: {e}")
                    # Optionally, you could try to select the first available valid option here
            else:
                logger.info("No location/department provided, skipping selection.")

            # --- Input Subject ---
            logger.info("Locating subject input field...")
            subject_input = page.locator('input[name="title"], input[id="title"], input[type="text"][name="title"]').first
            await expect(subject_input).to_be_visible(timeout=5000)
            await expect(subject_input).to_be_enabled()
            logger.info("Subject field found. Clearing and entering subject...")
            await subject_input.clear()
            await subject_input.fill(subject)
            subject_value = await subject_input.input_value()
            logger.info(f'Subject entered: "{subject_value}"')

            # --- Input Description ---
            logger.info("Locating description textarea...")
            description_textarea = page.locator('textarea[name="description"], textarea.inputstyle, textarea').first
            await expect(description_textarea).to_be_visible(timeout=5000)
            await expect(description_textarea).to_be_enabled()
            logger.info("Description textarea found. Clearing and entering description...")
            await description_textarea.clear()
            await description_textarea.fill(description)
            description_value = await description_textarea.input_value()
            logger.info(f"Description entered ({len(description_value)} characters): \"{description_value[:50]}...\"")

            # --- Wait a moment before submitting ---
            await page.wait_for_timeout(2000)

            # --- Click Submit New Case button ---
            submit_button = page.locator("input").filter(has_text="Submit New Case").first
            await expect(submit_button).to_be_visible()
            await expect(submit_button).to_be_enabled()

            logger.info("Clicking 'Submit New Case' button...")
            await submit_button.click()
            logger.info("'Submit New Case' button clicked. Waiting for final state...")

            # Wait for a potential success message or navigation
            await page.wait_for_load_state('networkidle')
            # You might want to add an assertion here to confirm successful submission
            # For example, check for a success message on the next page
            # await expect(page.locator("text=Ticket submitted successfully")).to_be_visible()

            logger.info("Automation complete.")
            return {"status": "success", "message": "Ticket submitted successfully."}

        except Exception as e:
            logger.error(f"An error occurred during automation: {e}")
            # Capture screenshot on error for debugging
            try:
                screenshot_path = "error_screenshot.png"
                await page.screenshot(path=screenshot_path)
                logger.error(f"Screenshot saved to {screenshot_path}")
            except Exception as ss_error:
                logger.error(f"Failed to save screenshot: {ss_error}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Automation failed: {e}"
            )
        finally:
            await browser.close()

@app.get("/")
async def root():
    return {"message": "Welcome to the Ticket Submission API. Use /docs for API documentation."}

@app.post("/submit-ticket")
async def submit_ticket(request: TicketSubmissionRequest):
    """
    Submits a new ticket to the helpdesk system.
    """
    try:
        result = await submit_ticket_automation(
            category=request.category,
            subcategory=request.subcategory,
            location=request.location,
            subject=request.subject,
            description=request.description
        )
        return result
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Unexpected error in /submit-ticket endpoint: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {e}"
        )
