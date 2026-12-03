import asyncio
import csv
from playwright.async_api import async_playwright

async def run_scraper():
    search_terms = ["Amul Milk", "Tata Tea", "Bru Coffee", "Coca Cola", "Lays Chips"]
    all_results = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled"])
        
        for term in search_terms:
            print(f"Scraping: {term}...")
            
            # --- BLINKIT ---
            context_b = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0")
            page_b = await context_b.new_page()
            try:
                await page_b.goto("https://blinkit.com/", wait_until="domcontentloaded")
                await page_b.wait_for_timeout(5000)
                await page_b.locator("input").first.click()
                await page_b.keyboard.type(term, delay=30)
                await page_b.keyboard.press("Enter")
                await page_b.wait_for_timeout(4000)
                
                b_data = await page_b.evaluate('''() => {
                    let res = [];
                    document.querySelectorAll('div[role="button"]').forEach(card => {
                        let text = card.innerText;
                        if (text.includes('₹') && text.includes('ADD')) {
                            let lines = text.split('\\n').map(l => l.trim()).filter(l => l);
                            if (lines.length >= 4) res.push({Platform: "Blinkit", Product: lines[1], Size: lines[2], Price: lines[3]});
                        }
                    });
                    return res;
                }''')
                for item in b_data:
                    item['Category'] = term
                    all_results.append(item)
            except Exception as e:
                print(f"Blinkit error on {term}: {e}")
            finally:
                await context_b.close()

            # --- ZEPTO ---
            context_z = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0")
            page_z = await context_z.new_page()
            try:
                await page_z.goto("https://www.zepto.com/", wait_until="domcontentloaded")
                await page_z.wait_for_timeout(6000)
                await page_z.locator("input").first.click()
                await page_z.keyboard.type(term, delay=30)
                await page_z.keyboard.press("Enter")
                await page_z.wait_for_timeout(4000)
                
                z_data = await page_z.evaluate('''() => {
                    let res = [];
                    const elements = Array.from(document.querySelectorAll('div, span'));
                    let prices = elements.filter(el => el.textContent.includes('₹') && el.textContent.length < 10).map(el => el.textContent.trim());
                    [...new Set(prices)].slice(0, 5).forEach(p => {
                        res.push({Platform: "Zepto", Product: "Zepto Item", Size: "N/A", Price: p});
                    });
                    return res;
                }''')
                for item in z_data:
                    item['Category'] = term
                    all_results.append(item)
            except Exception as e:
                print(f"Zepto error on {term}: {e}")
            finally:
                await context_z.close()

        await browser.close()

    # Save to CSV
    with open('prices.csv', mode='w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=["Category", "Platform", "Product", "Size", "Price"])
        writer.writeheader()
        writer.writerows(all_results)
    
    print(f"Successfully saved {len(all_results)} items to prices.csv")

if __name__ == "__main__":
    asyncio.run(run_scraper())