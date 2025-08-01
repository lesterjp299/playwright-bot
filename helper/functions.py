"""
Helper functions for ticket automation
Located at: helper/functions.py
"""

import logging
from playwright.async_api import Page, expect
from typing import Dict, Any

# Configure logging
logger = logging.getLogger(__name__)

# Configuration constants
WEBSITE_CONFIG = {
    "base_url": "https://mantaidesk.sunway.edu.my/",
    "helpdesk_url": "https://mantaidesk.sunway.edu.my/index.php?module=helpdesk&cat=create_ticket",
    "username": "dts01",
    "password": "ItsSunny2D@y"
}

class LoginHelper:
    """Helper class for login-related operations"""
    
    @staticmethod
    async def perform_login(page: Page) -> bool:
        """
        Handle the login process on the MantaiDesk website
        
        Args:
            page: Playwright Page object
            
        Returns:
            bool: True if login successful, False otherwise
        """
        try:
            logger.info(f"Navigating to {WEBSITE_CONFIG['base_url']}...")
            await page.goto(WEBSITE_CONFIG['base_url'], wait_until='networkidle')
            logger.info("Login page loaded")

            # Login form elements
            username_input = page.locator('input[type="text"]').first
            password_input = page.locator('input[type="password"]').first
            login_button = page.locator('input[type="submit"][value="Login"]')

            # Fill credentials
            await expect(username_input).to_be_visible()
            await expect(username_input).to_be_enabled()
            await username_input.fill(WEBSITE_CONFIG['username'])
            logger.info("Username entered")

            await expect(password_input).to_be_visible()
            await expect(password_input).to_be_enabled()
            await password_input.fill(WEBSITE_CONFIG['password'])
            logger.info("Password entered")

            # Click login
            await expect(login_button).to_be_visible()
            await expect(login_button).to_be_enabled()
            await login_button.click()
            logger.info("Login button clicked")

            await page.wait_for_load_state('networkidle')
            logger.info("Login completed successfully")
            return True

        except Exception as e:
            logger.error(f"Login failed: {e}")
            return False

    @staticmethod
    async def verify_login_status(page: Page) -> bool:
        """
        Verify if user is currently logged in
        
        Args:
            page: Playwright Page object
            
        Returns:
            bool: True if logged in, False otherwise
        """
        try:
            # You can customize this check based on what appears after login
            # For example, check for a logout button or user profile element
            await page.wait_for_timeout(1000)
            
            # Check if we're still on login page (indicates login failed)
            current_url = page.url
            if "login" in current_url.lower() or current_url == WEBSITE_CONFIG['base_url']:
                # Check if login form is still visible
                login_form = page.locator('input[type="submit"][value="Login"]')
                is_login_visible = await login_form.is_visible()
                return not is_login_visible
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to verify login status: {e}")
            return False

    @staticmethod
    async def get_login_credentials() -> Dict[str, str]:
        """
        Get login credentials (could be extended to read from env vars or config)
        
        Returns:
            Dict containing username and password
        """
        return {
            "username": WEBSITE_CONFIG['username'],
            "password": WEBSITE_CONFIG['password']
        }

    @staticmethod
    async def navigate_to_login_page(page: Page) -> bool:
        """
        Navigate specifically to the login page
        
        Args:
            page: Playwright Page object
            
        Returns:
            bool: True if navigation successful, False otherwise
        """
        try:
            logger.info(f"Navigating to login page: {WEBSITE_CONFIG['base_url']}")
            await page.goto(WEBSITE_CONFIG['base_url'], wait_until='networkidle')
            
            # Verify login form is present
            login_button = page.locator('input[type="submit"][value="Login"]')
            await expect(login_button).to_be_visible(timeout=10000)
            
            logger.info("Successfully navigated to login page")
            return True
            
        except Exception as e:
            logger.error(f"Failed to navigate to login page: {e}")
            return False

class SessionManager:
    """Helper class for managing login sessions"""
    
    def __init__(self):
        self.is_logged_in = False
        self.login_timestamp = None
        self.session_data = {}

    async def ensure_logged_in(self, page: Page) -> bool:
        """
        Ensure user is logged in, login if necessary
        
        Args:
            page: Playwright Page object
            
        Returns:
            bool: True if logged in (or successfully logged in), False otherwise
        """
        if self.is_logged_in:
            # Verify session is still valid
            is_valid = await LoginHelper.verify_login_status(page)
            if is_valid:
                logger.info("Already logged in and session is valid")
                return True
            else:
                logger.info("Session expired, need to re-login")
                self.is_logged_in = False

        # Perform login
        login_success = await LoginHelper.perform_login(page)
        if login_success:
            self.is_logged_in = True
            import datetime
            self.login_timestamp = datetime.datetime.now()
            logger.info("Login successful, session established")
            return True
        else:
            logger.error("Login failed")
            return False

    def reset_session(self):
        """Reset the session state"""
        self.is_logged_in = False
        self.login_timestamp = None
        self.session_data = {}
        logger.info("Session state reset")