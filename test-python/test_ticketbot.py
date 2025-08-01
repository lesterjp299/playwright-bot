#to run this script, ensure you have Playwright installed and run with `python test_ticketbot.py`
import asyncio
from playwright.async_api import async_playwright, Page, Locator, expect

async def run():
    print("Starting the ticket submission automation...")
    
    # IMPORTANT: Replace with the actual URL of your ticket submission page
    website_url = "https://mantaidesk.sunway.edu.my/"
    helpdesk_cases_url = "https://mantaidesk.sunway.edu.my/index.php?module=helpdesk&cat=create_ticket"
    username = "dts01"
    password = "ItsSunny2D@y"

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # Set headless=True for running without a visible browser or False for running with a visible browser
        context = await browser.new_context()
        page = await context.new_page()

        print(f"Navigating to {website_url}...")
        await page.goto(website_url)
        print("Page loaded.")

        # --- Login Steps ---
        print("Attempting to log in...")
        username_input = page.locator('input[type="text"]').first
        password_input = page.locator('input[type="password"]').first
        login_button = page.locator('input[type="submit"][value="Login"]')

        await expect(username_input).to_be_visible()
        await expect(username_input).to_be_enabled()
        await username_input.fill(username)
        print("Username entered.")

        await expect(password_input).to_be_visible()
        await expect(password_input).to_be_enabled()
        await password_input.fill(password)
        print("Password entered.")

        await expect(login_button).to_be_visible()
        await expect(login_button).to_be_enabled()
        await login_button.click()
        print("Login button clicked. Waiting for navigation after login...")

        await page.wait_for_load_state('networkidle')
        print("Login process completed.")

        # --- Directly navigate to Helpdesk Cases URL ---
        print(f"Directly navigating to Helpdesk Cases URL: {helpdesk_cases_url}...")
        await page.goto(helpdesk_cases_url)
        await page.wait_for_load_state('networkidle')
        print("Navigated to Helpdesk Cases page.")

        # --- Select Category ---
        category_dropdown = page.locator("select").filter(has_text="--==Select Category==--").first
        
        await expect(category_dropdown).to_be_visible()
        await expect(category_dropdown).to_be_enabled()
        
        print("Selecting category...")
        await category_dropdown.select_option(label="IT Infra & Facilities")
        print("Category selected.")

        # --- Handle Sub-Category (if it appears) ---
        # Wait a moment for the sub-category to populate after category selection
        await page.wait_for_timeout(2000)
        
        sub_category_dropdown = page.locator("select[name='sub_category_id']")

        try:
            await expect(sub_category_dropdown).to_be_visible(timeout=5000)
            await expect(sub_category_dropdown).to_be_enabled()
            print("Sub-category dropdown appeared.")
            
            # Get all available options first
            options = await sub_category_dropdown.locator('option').all_text_contents()
            print("Available sub-category options:", options)
            
            # Try to find and select a valid option
            option_selected = False
            preferred_options = ["Internet/ Network Access", "Network", "Internet", "Access"]
            
            for preferred_option in preferred_options:
                matching_option = None
                for option in options:
                    if (preferred_option.lower() in option.lower() and 
                        option != "--==Select One==--"):
                        matching_option = option
                        break
                
                if matching_option:
                    print(f'Selecting sub-category: "{matching_option}"')
                    await sub_category_dropdown.select_option(label=matching_option)
                    print("Sub-category selected successfully.")
                    option_selected = True
                    break
            
            # If no preferred option found, select the first non-default option
            if not option_selected:
                first_valid_option = None
                for option in options:
                    if option != "--==Select One==--" and option.strip() != "":
                        first_valid_option = option
                        break
                
                if first_valid_option:
                    print(f'No preferred option found. Selecting first available: "{first_valid_option}"')
                    await sub_category_dropdown.select_option(label=first_valid_option)
                    print("Sub-category selected successfully.")
                else:
                    print("No valid sub-category options available.")
            
        except Exception as error:
            print("Sub-category dropdown error:", str(error))

        # --- Select Location/Department ---
        # Wait a moment for the location dropdown to be ready
        await page.wait_for_timeout(1000)
        
        location_dropdown = page.locator("select[name*='location'], select[name*='department'], select[name*='dept']").first

        try:
            await expect(location_dropdown).to_be_visible(timeout=5000)
            await expect(location_dropdown).to_be_enabled()

            # Get all available location options
            location_options = await location_dropdown.locator('option').all_text_contents()
            print("Available location/department options:", location_options)

            print("Selecting location/department...")
            
            # Try to find the exact option or a similar one
            preferred_locations = ["IT Services (its)", "IT Services", "ITS", "IT"]
            location_selected = False
            
            for preferred_location in preferred_locations:
                matching_location = None
                for option in location_options:
                    if (preferred_location.lower() in option.lower() and 
                        option != "--==Select One==--"):
                        matching_location = option
                        break
                
                if matching_location:
                    print(f'Selecting location: "{matching_location}"')
                    await location_dropdown.select_option(label=matching_location)
                    print("Location/Department selected successfully.")
                    location_selected = True
                    break
            
            # If no preferred location found, select the first non-default option
            if not location_selected:
                first_valid_location = None
                for option in location_options:
                    if option != "--==Select One==--" and option.strip() != "":
                        first_valid_location = option
                        break
                
                if first_valid_location:
                    print(f'No preferred location found. Selecting first available: "{first_valid_location}"')
                    await location_dropdown.select_option(label=first_valid_location)
                    print("Location/Department selected successfully.")
                else:
                    print("No valid location/department options available.")
            
        except Exception as error:
            print("Location/Department dropdown error:", str(error))

        # --- Input Subject ---
        print("Locating subject input field...")
        
        subject_input = None
        
        # Try different strategies to find the subject field
        try:
            print("Trying strategy: by name 'title'")
            subject_input = page.locator('input[name="title"]')
            await expect(subject_input).to_be_visible(timeout=3000)
            await expect(subject_input).to_be_enabled()
            print("✓ Subject field found using: by name 'title'")
        except:
            try:
                print("Trying strategy: by id 'title'")
                subject_input = page.locator('input[id="title"]')
                await expect(subject_input).to_be_visible(timeout=3000)
                await expect(subject_input).to_be_enabled()
                print("✓ Subject field found using: by id 'title'")
            except:
                try:
                    print("Trying strategy: by name and type")
                    subject_input = page.locator('input[type="text"][name="title"]')
                    await expect(subject_input).to_be_visible(timeout=3000)
                    await expect(subject_input).to_be_enabled()
                    print("✓ Subject field found using: by name and type")
                except:
                    print("ERROR: Could not locate subject input field!")
                    raise Exception("Subject field not found")
        
        # Clear the field first, then fill
        print("Clearing and entering subject...")
        await subject_input.clear()
        await subject_input.fill("this is a test")
        
        # Verify the text was entered
        subject_value = await subject_input.input_value()
        print(f'Subject entered: "{subject_value}"')

        # --- Input Description ---
        print("Locating description textarea...")
        
        description_textarea = None
        
        # Try different strategies to find the description field
        try:
            print("Trying strategy: by name 'description'")
            description_textarea = page.locator('textarea[name="description"]')
            await expect(description_textarea).to_be_visible(timeout=3000)
            await expect(description_textarea).to_be_enabled()
            print("✓ Description field found using: by name 'description'")
        except:
            try:
                print("Trying strategy: by class 'inputstyle' textarea")
                description_textarea = page.locator('textarea.inputstyle')
                await expect(description_textarea).to_be_visible(timeout=3000)
                await expect(description_textarea).to_be_enabled()
                print("✓ Description field found using: by class 'inputstyle' textarea")
            except:
                try:
                    print("Trying strategy: first textarea")
                    description_textarea = page.locator('textarea').first
                    await expect(description_textarea).to_be_visible(timeout=3000)
                    await expect(description_textarea).to_be_enabled()
                    print("✓ Description field found using: first textarea")
                except Exception as error:
                    print(f"ERROR: Could not locate description textarea field! - {str(error)}")
                    raise Exception("Description field not found")

        # Clear the field first, then fill
        print("Clearing and entering description...")
        await description_textarea.clear()
        
        description_text = "I tried pressing the power button multiple times, but nothing happens. There are no lights or sounds. I need this fixed as soon as possible to continue my work."
        
        # Use fill method (faster than typing)
        await description_textarea.fill(description_text)
        
        # Verify the text was entered
        description_value = await description_textarea.input_value()
        print(f"Description entered ({len(description_value)} characters): \"{description_value[:50]}...\"")

        # --- Wait a moment before submitting ---
        await page.wait_for_timeout(2000)

        # --- Click Submit New Case button ---
        submit_button = page.locator("input").filter(has_text="Submit New Case").first

        await expect(submit_button).to_be_visible()
        await expect(submit_button).to_be_enabled()

        print("Clicking 'Submit New Case' button...")
        await submit_button.click()
        print("'Submit New Case' button clicked.")

        # Wait to observe the result
        await page.wait_for_timeout(5000)

        print("Automation complete.")
        await browser.close()

# Run the script
async def main():
    try:
        await run()
    except Exception as error:
        print("An error occurred:", str(error))
        return 1
    return 0

if __name__ == "__main__":
    exit_code = asyncio.run(main())