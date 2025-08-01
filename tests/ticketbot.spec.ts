import { chromium, expect, Page, Locator } from '@playwright/test';

async function run(): Promise<void> {
    // IMPORTANT: Replace with the actual URL of your ticket submission page
    const websiteUrl: string = "https://mantaidesk.sunway.edu.my/"; 
    const helpdeskCasesUrl: string = "https://mantaidesk.sunway.edu.my/index.php?module=helpdesk&cat=create_ticket";
    const username = "dts01";
    const password = "ItsSunny2D@y";

    const browser = await chromium.launch({ headless: true }); // Set headless: true for running without a visible browser or false for running with a visible browser
    const context = await browser.newContext();
    const page: Page = await context.newPage();

    console.log(`Navigating to ${websiteUrl}...`);
    await page.goto(websiteUrl);
    console.log("Page loaded.");

    // --- Login Steps ---
    console.log("Attempting to log in...");
    const usernameInput: Locator = page.locator('input[type="text"]').first(); 
    const passwordInput: Locator = page.locator('input[type="password"]').first(); 
    const loginButton: Locator = page.locator('input[type="submit"][value="Login"]'); 

    await expect(usernameInput).toBeVisible();
    await expect(usernameInput).toBeEnabled();
    await usernameInput.fill(username);
    console.log("Username entered.");

    await expect(passwordInput).toBeVisible();
    await expect(passwordInput).toBeEnabled();
    await passwordInput.fill(password);
    console.log("Password entered.");

    await expect(loginButton).toBeVisible();
    await expect(loginButton).toBeEnabled();
    await loginButton.click();
    console.log("Login button clicked. Waiting for navigation after login...");

    await page.waitForLoadState('networkidle');
    console.log("Login process completed.");

    // --- Directly navigate to Helpdesk Cases URL ---
    console.log(`Directly navigating to Helpdesk Cases URL: ${helpdeskCasesUrl}...`);
    await page.goto(helpdeskCasesUrl);
    await page.waitForLoadState('networkidle');
    console.log("Navigated to Helpdesk Cases page.");

    // --- Select Category ---
    const categoryDropdown: Locator = page.locator("select", { hasText: "--==Select Category==--" }).first();
    
    await expect(categoryDropdown).toBeVisible();
    await expect(categoryDropdown).toBeEnabled();
    
    console.log("Selecting category...");
    await categoryDropdown.selectOption({ label: "IT Infra & Facilities" });
    console.log("Category selected.");

    // --- Handle Sub-Category (if it appears) ---
    // Wait a moment for the sub-category to populate after category selection
    await page.waitForTimeout(2000);
    
    const subCategoryDropdown: Locator = page.locator("select[name='sub_category_id']");

    try {
        await expect(subCategoryDropdown).toBeVisible({ timeout: 5000 });
        await expect(subCategoryDropdown).toBeEnabled();
        console.log("Sub-category dropdown appeared.");
        
        // Get all available options first
        const options = await subCategoryDropdown.locator('option').allTextContents();
        console.log("Available sub-category options:", options);
        
        // Try to find and select a valid option
        let optionSelected = false;
        const preferredOptions = ["Internet/ Network Access", "Network", "Internet", "Access"];
        
        for (const preferredOption of preferredOptions) {
            const matchingOption = options.find(option => 
                option.toLowerCase().includes(preferredOption.toLowerCase()) && 
                option !== "--==Select One==--"
            );
            
            if (matchingOption) {
                console.log(`Selecting sub-category: "${matchingOption}"`);
                await subCategoryDropdown.selectOption({ label: matchingOption });
                console.log("Sub-category selected successfully.");
                optionSelected = true;
                break;
            }
        }
        
        // If no preferred option found, select the first non-default option
        if (!optionSelected) {
            const firstValidOption = options.find(option => 
                option !== "--==Select One==--" && option.trim() !== ""
            );
            
            if (firstValidOption) {
                console.log(`No preferred option found. Selecting first available: "${firstValidOption}"`);
                await subCategoryDropdown.selectOption({ label: firstValidOption });
                console.log("Sub-category selected successfully.");
            } else {
                console.log("No valid sub-category options available.");
            }
        }
        
    } catch (error) {
        console.log("Sub-category dropdown error:", error.message);
    }

    // --- Select Location/Department ---
    // Wait a moment for the location dropdown to be ready
    await page.waitForTimeout(1000);
    
    const locationDropdown: Locator = page.locator("select[name*='location'], select[name*='department'], select[name*='dept']").first();

    try {
        await expect(locationDropdown).toBeVisible({ timeout: 5000 });
        await expect(locationDropdown).toBeEnabled();

        // Get all available location options
        const locationOptions = await locationDropdown.locator('option').allTextContents();
        console.log("Available location/department options:", locationOptions);

        console.log("Selecting location/department...");
        
        // Try to find the exact option or a similar one
        const preferredLocations = ["IT Services (its)", "IT Services", "ITS", "IT"];
        let locationSelected = false;
        
        for (const preferredLocation of preferredLocations) {
            const matchingLocation = locationOptions.find(option => 
                option.toLowerCase().includes(preferredLocation.toLowerCase()) && 
                option !== "--==Select One==--"
            );
            
            if (matchingLocation) {
                console.log(`Selecting location: "${matchingLocation}"`);
                await locationDropdown.selectOption({ label: matchingLocation });
                console.log("Location/Department selected successfully.");
                locationSelected = true;
                break;
            }
        }
        
        // If no preferred location found, select the first non-default option
        if (!locationSelected) {
            const firstValidLocation = locationOptions.find(option => 
                option !== "--==Select One==--" && option.trim() !== ""
            );
            
            if (firstValidLocation) {
                console.log(`No preferred location found. Selecting first available: "${firstValidLocation}"`);
                await locationDropdown.selectOption({ label: firstValidLocation });
                console.log("Location/Department selected successfully.");
            } else {
                console.log("No valid location/department options available.");
            }
        }
        
    } catch (error) {
        console.log("Location/Department dropdown error:", error.message);
    }

    // --- Input Subject (now we know it's name="title") ---
    console.log("Locating subject input field...");
    
    // Based on debugging, we know the subject field has name="title" and id="title"
    let subjectInput: Locator | null = null;
    const subjectStrategies = [
        { name: "by name 'title'", locator: () => page.locator('input[name="title"]') },
        { name: "by id 'title'", locator: () => page.locator('input[id="title"]') },
        { name: "by name and type", locator: () => page.locator('input[type="text"][name="title"]') },
    ];
    
    for (const strategy of subjectStrategies) {
        try {
            console.log(`Trying strategy: ${strategy.name}`);
            const locator = strategy.locator();
            await expect(locator).toBeVisible({ timeout: 3000 });
            await expect(locator).toBeEnabled();
            subjectInput = locator;
            console.log(`✓ Subject field found using: ${strategy.name}`);
            break;
        } catch (error) {
            console.log(`✗ Strategy failed: ${strategy.name}`);
        }
    }
    
    if (!subjectInput) {
        console.log("ERROR: Could not locate subject input field!");
        throw new Error("Subject field not found");
    }
    
    // Clear the field first, then fill
    console.log("Clearing and entering subject...");
    await subjectInput.clear();
    await subjectInput.fill("this is a test");
    
    // Verify the text was entered
    const subjectValue = await subjectInput.inputValue();
    console.log(`Subject entered: "${subjectValue}"`);

    // --- Input Description (now we know it's name="description") ---
    console.log("Locating description textarea...");
    
    // Based on debugging, we know the description field has name="description"
    let descriptionTextarea: Locator | null = null;
    const descriptionStrategies = [
        { name: "by name 'description'", locator: () => page.locator('textarea[name="description"]') },
        { name: "by class 'inputstyle' textarea", locator: () => page.locator('textarea.inputstyle') },
        { name: "first textarea", locator: () => page.locator('textarea').first() },
    ];
    
    for (const strategy of descriptionStrategies) {
        try {
            console.log(`Trying strategy: ${strategy.name}`);
            const locator = strategy.locator();
            await expect(locator).toBeVisible({ timeout: 3000 });
            await expect(locator).toBeEnabled();
            descriptionTextarea = locator;
            console.log(`✓ Description field found using: ${strategy.name}`);
            break;
        } catch (error) {
            console.log(`✗ Strategy failed: ${strategy.name} - ${error.message}`);
        }
    }

    if (!descriptionTextarea) {
        console.log("ERROR: Could not locate description textarea field!");
        throw new Error("Description field not found");
    }

    // Clear the field first, then fill
    console.log("Clearing and entering description...");
    await descriptionTextarea.clear();
    
    const descriptionText = "I tried pressing the power button multiple times, but nothing happens. There are no lights or sounds. I need this fixed as soon as possible to continue my work.";
    
    // Use fill method (faster than typing)
    await descriptionTextarea.fill(descriptionText);
    
    // Verify the text was entered
    const descriptionValue = await descriptionTextarea.inputValue();
    console.log(`Description entered (${descriptionValue.length} characters): "${descriptionValue.substring(0, 50)}..."`);

    // --- Wait a moment before submitting ---
    await page.waitForTimeout(2000);

    // --- Click Submit New Case button ---
    const submitButton: Locator = page.locator("input", { hasText: "Submit New Case" }).first();

    await expect(submitButton).toBeVisible();
    await expect(submitButton).toBeEnabled();

    console.log("Clicking 'Submit New Case' button...");
    await submitButton.click();
    console.log("'Submit New Case' button clicked.");

    // Wait to observe the result
    await page.waitForTimeout(5000);

    console.log("Automation complete.");
    await browser.close();
}

// Immediately invoked async function to run the script
(async () => {
    try {
        await run();
    } catch (error) {
        console.error("An error occurred:", error);
        // Don't exit the process immediately to allow for debugging
        process.exitCode = 1;
    }
})();