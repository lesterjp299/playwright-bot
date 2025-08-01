# to run this script, ensure you have Playwright installed and run with `python debug_test.py`
import asyncio
from playwright.async_api import async_playwright, expect

async def debug_run():
    print("Starting debug version...")
    
    website_url = "https://mantaidesk.sunway.edu.my/"
    username = "dts01"
    password = "ItsSunny2D@y"

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        print(f"Navigating to {website_url}...")
        await page.goto(website_url)
        print("Page loaded.")

        # Wait a bit for page to fully load
        await page.wait_for_timeout(3000)

        print("Looking for login elements...")
        
        # Try to find elements step by step
        try:
            print("Looking for username input...")
            username_inputs = await page.locator('input[type="text"]').count()
            print(f"Found {username_inputs} text inputs")
            
            if username_inputs > 0:
                username_input = page.locator('input[type="text"]').first()
                print("Username input located")
                
                await username_input.fill(username)
                print("Username filled")
            
            print("Looking for password input...")
            password_inputs = await page.locator('input[type="password"]').count()
            print(f"Found {password_inputs} password inputs")
            
            if password_inputs > 0:
                password_input = page.locator('input[type="password"]').first()
                print("Password input located")
                
                await password_input.fill(password)
                print("Password filled")
            
            print("Looking for login button...")
            login_buttons = await page.locator('input[type="submit"][value="Login"]').count()
            print(f"Found {login_buttons} login buttons")
            
            if login_buttons > 0:
                login_button = page.locator('input[type="submit"][value="Login"]')
                print("Login button located")
                
                await login_button.click()
                print("Login button clicked")
                
                # Wait for navigation
                await page.wait_for_load_state('networkidle')
                print("Navigation completed")
        
        except Exception as e:
            print(f"Debug error: {str(e)}")
            import traceback
            traceback.print_exc()

        # Wait before closing
        await page.wait_for_timeout(5000)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(debug_run())