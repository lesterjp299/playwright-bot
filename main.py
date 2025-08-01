import asyncio
from playwright.async_api import async_playwright, Page, expect, BrowserContext
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
import logging
from typing import Optional, Dict, Any

# Import helper functions
from helper.functions import LoginHelper, SessionManager, WEBSITE_CONFIG

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Define the request body model using Pydantic
class TicketSubmissionRequest(BaseModel):
    category: str
    subcategory: str | None = None
    location: str | None = None
    subject: str
    description: str

class TicketAutomationService:
    """Service class to handle all ticket automation operations"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.session_manager = SessionManager()

    async def initialize_browser(self, headless: bool = True) -> None:
        """Initialize browser and context"""
        try:
            playwright = await async_playwright().start()
            self.browser = await playwright.chromium.launch(headless=headless)
            self.context = await self.browser.new_context()
            self.page = await self.context.new_page()
            logger.info("Browser initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize browser: {e}")
            raise

    async def ensure_logged_in(self) -> bool:
        """Ensure user is logged in using helper function"""
        return await self.session_manager.ensure_logged_in(self.page)

    async def navigate_to_helpdesk(self) -> bool:
        """Navigate to helpdesk ticket creation page"""
        try:
            logger.info(f"Navigating to helpdesk page: {WEBSITE_CONFIG['helpdesk_url']}")
            await self.page.goto(WEBSITE_CONFIG['helpdesk_url'], wait_until='networkidle')
            logger.info("Successfully navigated to helpdesk page")
            return True
        except Exception as e:
            logger.error(f"Failed to navigate to helpdesk: {e}")
            return False

    async def select_category(self, category: str) -> bool:
        """Select ticket category"""
        try:
            logger.info(f"Selecting category: '{category}'")
            category_dropdown = self.page.locator("select").filter(has_text="--==Select Category==--").first
            await expect(category_dropdown).to_be_visible()
            await expect(category_dropdown).to_be_enabled()
            await category_dropdown.select_option(label=category)
            logger.info("Category selected successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to select category '{category}': {e}")
            return False

    async def select_subcategory(self, subcategory: Optional[str]) -> bool:
        """Select ticket subcategory if provided"""
        if not subcategory:
            logger.info("No subcategory provided, skipping")
            return True

        try:
            logger.info(f"Selecting subcategory: '{subcategory}'")
            await self.page.wait_for_timeout(2000)  # Wait for subcategory to populate
            
            sub_category_dropdown = self.page.locator("select[name='sub_category_id']")
            await expect(sub_category_dropdown).to_be_visible(timeout=5000)
            await expect(sub_category_dropdown).to_be_enabled()
            await sub_category_dropdown.select_option(label=subcategory)
            logger.info("Subcategory selected successfully")
            return True
        except Exception as e:
            logger.warning(f"Could not select subcategory '{subcategory}': {e}")
            return False

    async def select_location(self, location: Optional[str]) -> bool:
        """Select location/department if provided"""
        if not location:
            logger.info("No location provided, skipping")
            return True

        try:
            logger.info(f"Selecting location: '{location}'")
            await self.page.wait_for_timeout(1000)
            
            location_dropdown = self.page.locator("select[name*='location'], select[name*='department'], select[name*='dept']").first
            await expect(location_dropdown).to_be_visible(timeout=5000)
            await expect(location_dropdown).to_be_enabled()
            await location_dropdown.select_option(label=location)
            logger.info("Location selected successfully")
            return True
        except Exception as e:
            logger.warning(f"Could not select location '{location}': {e}")
            return False

    async def fill_ticket_details(self, subject: str, description: str) -> bool:
        """Fill in ticket subject and description"""
        try:
            # Fill subject
            logger.info("Filling ticket subject")
            subject_input = self.page.locator('input[name="title"], input[id="title"], input[type="text"][name="title"]').first
            await expect(subject_input).to_be_visible(timeout=5000)
            await expect(subject_input).to_be_enabled()
            await subject_input.clear()
            await subject_input.fill(subject)
            
            subject_value = await subject_input.input_value()
            logger.info(f'Subject entered: "{subject_value}"')

            # Fill description
            logger.info("Filling ticket description")
            description_textarea = self.page.locator('textarea[name="description"], textarea.inputstyle, textarea').first
            await expect(description_textarea).to_be_visible(timeout=5000)
            await expect(description_textarea).to_be_enabled()
            await description_textarea.clear()
            await description_textarea.fill(description)
            
            description_value = await description_textarea.input_value()
            logger.info(f"Description entered ({len(description_value)} characters)")
            return True

        except Exception as e:
            logger.error(f"Failed to fill ticket details: {e}")
            return False

    async def submit_ticket(self) -> bool:
        """Submit the ticket"""
        try:
            logger.info("Submitting ticket")
            await self.page.wait_for_timeout(2000)  # Brief pause before submission
            
            submit_button = self.page.locator("input").filter(has_text="Submit New Case").first
            await expect(submit_button).to_be_visible()
            await expect(submit_button).to_be_enabled()
            await submit_button.click()
            
            await self.page.wait_for_load_state('networkidle')
            logger.info("Ticket submitted successfully")
            return True

        except Exception as e:
            logger.error(f"Failed to submit ticket: {e}")
            return False

    async def cleanup(self) -> None:
        """Clean up browser resources"""
        try:
            if self.browser:
                await self.browser.close()
                logger.info("Browser closed successfully")
            self.session_manager.reset_session()
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

# Global service instance for session management
automation_service = TicketAutomationService()

async def submit_ticket_automation(
    category: str,
    subcategory: str | None,
    location: str | None,
    subject: str,
    description: str
) -> Dict[str, Any]:
    """
    Main automation function that orchestrates the entire ticket submission process
    """
    logger.info("Starting ticket submission automation")
    
    try:
        # Initialize browser if not already done
        if not automation_service.browser:
            await automation_service.initialize_browser(headless=True)

        # Ensure login using helper function
        login_success = await automation_service.ensure_logged_in()
        if not login_success:
            raise Exception("Login failed")

        # Navigate to helpdesk
        nav_success = await automation_service.navigate_to_helpdesk()
        if not nav_success:
            raise Exception("Failed to navigate to helpdesk")

        # Fill form step by step
        steps = [
            ("category", automation_service.select_category(category)),
            ("subcategory", automation_service.select_subcategory(subcategory)),
            ("location", automation_service.select_location(location)),
            ("details", automation_service.fill_ticket_details(subject, description)),
            ("submit", automation_service.submit_ticket())
        ]

        for step_name, step_coroutine in steps:
            success = await step_coroutine
            if not success and step_name in ["category", "details", "submit"]:
                # Critical steps that must succeed
                raise Exception(f"Critical step '{step_name}' failed")

        logger.info("Ticket submission automation completed successfully")
        return {"status": "success", "message": "Ticket submitted successfully"}

    except Exception as e:
        logger.error(f"Automation failed: {e}")
        # Don't cleanup on error to allow for debugging/retry
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Automation failed: {e}"
        )

# FastAPI App
app = FastAPI(
    title="Ticket Submission Automation API",
    description="API to automate ticket submission using Playwright with helper functions.",
    version="2.1.0"
)

@app.get("/")
async def root():
    return {"message": "Welcome to the Ticket Submission API v2.1 with Helper Functions. Use /docs for API documentation."}

@app.post("/submit-ticket")
async def submit_ticket(request: TicketSubmissionRequest):
    """Submit a new ticket to the helpdesk system"""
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

@app.get("/status")
async def get_status():
    """Get current automation service status"""
    return {
        "browser_initialized": automation_service.browser is not None,
        "logged_in": automation_service.session_manager.is_logged_in,
        "login_timestamp": automation_service.session_manager.login_timestamp,
        "service_ready": automation_service.browser is not None and automation_service.session_manager.is_logged_in
    }

# Cleanup on app shutdown
@app.on_event("shutdown")
async def shutdown_event():
    await automation_service.cleanup()