from selenium import webdriver
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
import json
import pandas as pd
import os
import re
from datetime import datetime
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium.common.exceptions import NoSuchElementException

SEARCH_QUERY = "JJK statues"

caps = DesiredCapabilities.CHROME
caps["goog:loggingPrefs"] = {"performance": "ALL"}

options = uc.ChromeOptions()
options.add_argument("--start-maximized")

driver = uc.Chrome(options=options, desired_capabilities=caps, use_subprocess=True)

all_products = []

def open_aliexpress():
    driver.get("https://Aliexpress.com")
    time.sleep(10)

    print("Page Loaded, performing search...")

    search = driver.find_element(By.ID, "search-words")
    search.send_keys(SEARCH_QUERY)
    search.send_keys(Keys.RETURN)

    print("Search submitted, waiting for results...")

    time.sleep(10)

def scrolldown():
    while True:
        try:
            element = driver.find_element(By.CLASS_NAME, "comet-pagination-next")
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
            print("The item has been found and scrolled to center!")
            break
        except NoSuchElementException:
            driver.execute_script("window.scrollBy(0, 500);")
            time.sleep(2)
            print("The element is not found, scroll through...")
        except Exception as e:
            print(f"An error has occurred: {e}")
            break
    time.sleep(5)

def next_page():
    try:
        next_button = driver.find_element(By.CLASS_NAME, "comet-pagination-next")
        if "comet-pagination-disabled" in next_button.get_attribute("class"):
            print("Next button is disabled. End of pages.")
            return False
        
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", next_button)
        time.sleep(0.5)
        driver.execute_script("arguments[0].click();", next_button)

        print("Navigated to the next page.")
        time.sleep(5)
        return True
    except NoSuchElementException:
        print("Next page button not found.")
    except Exception as e:
        print(f"An error occurred while navigating to the next page: {e}")

def go_to_first_page():
    try:
        first_page_button = driver.find_element(
            By.XPATH, '//li[contains(@class, "comet-pagination-item") and .//a[text()="1"]]'
        )
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", first_page_button)
        time.sleep(0.5)
        driver.execute_script("arguments[0].click();", first_page_button)
        print("Successfully navigated back to the first page!")
        time.sleep(8)
        return True
    except NoSuchElementException:
        print("First page button not found. Trying alternative method...")
        try:
            first_visible = driver.find_element(By.CSS_SELECTOR, "li.comet-pagination-item")
            driver.execute_script("arguments[0].click();", first_visible)
            print("Clicked on the first visible pagination item.")
            time.sleep(8)
            return True
        except:
            print("Failed to return to first page.")
            return False
    except Exception as e:
        print(f"Error while navigating to first page: {e}")
        return False

def read_logs():
    logs = driver.get_log("performance")
    for log in logs:
        msg = json.loads(log["message"])["message"]
        if msg["method"] == "Network.responseReceived":
            url = msg["params"]["response"]["url"]
            if "search-pc/index" in url:
                request_id = msg["params"]["requestId"]
                try:
                    body = driver.execute_cdp_cmd("Network.getResponseBody", {"requestId": request_id})
                    data = json.loads(body["body"])
                    print("FOUND JSON DATA")


                    # Uncomment below lines to save raw JSON for debugging
                    # with open("debug_raw_json.json", "w", encoding="utf-8") as f:
                    #     json.dump(data, f, ensure_ascii=False, indent=2)
                    # print("Saved raw JSON to debug_raw_json.json for debugging.")

                    return data
                except Exception as e:
                    print(f"Error reading body: {e}")
    print("JSON from search-pc/index was not found on this page.")
    return None

def parse_products(raw_data):
    
    if not raw_data:
        print("No raw_data.")
        return []
    
    items = raw_data.get('data', {}).get('result', {}).get('mods', {}).get('itemList', {}).get('content', [])

    if not items:
        print("No items found in JSON. Structure may have changed again.")
        print("Top-level keys:", list(raw_data.keys()))
        if 'data' in raw_data:
            print("data keys:", list(raw_data['data'].keys()))
        if 'result' in raw_data.get('data', {}):
            print("result keys:", list(raw_data['data']['result'].keys()))
        return []
    

    products = []

    for item in items:
        try:
            title = item.get('title', {}).get('displayTitle', '').strip()
            price_str = item.get('prices', {}).get('salePrice', {}).get('formattedPrice', 'N/A').strip()
            star_rating = item.get('evaluation', {}).get('starRating', 0)
            
            trade_desc = item.get('trade', {}).get('tradeDesc', '0 sold')
            orders_match = re.search(r'(\d+)', trade_desc.replace(',', '').replace('sold', ''))
            orders = int(orders_match.group(1)) if orders_match else 0
            
            product_id = item.get('productId', '')
            detail_url = f"https://www.aliexpress.com/item/{product_id}.html" if product_id else 'N/A'

            product = {
                'title': title,
                'price': price_str,
                'rating': star_rating,
                'orders': orders,
                'url': detail_url
            }
            products.append(product)
        except Exception as e:
            print(f"Error parsing item: {e}")
            continue
    print(f"Parsed {len(products)} products.")
    return products

def save_to_excel(products_list):
    if not products_list:
        print("No products to save.")
        return

    df = pd.DataFrame(products_list)
    df = df.sort_values(by='orders', ascending=False)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"aliexpress_products_{timestamp}.xlsx"
    df.to_excel(filename, index=False)
    print(f"Data saved to {filename} ({len(products_list)} products)")




def main():
    global all_products
    try:
        open_aliexpress()
        scrolldown()
        if not next_page():
            print("Couldn't go to second page. Exiting.")
            return
        
        page_num = 2
        while True:
            print(f"Processing page {page_num}...")
            scrolldown()

            raw_data = read_logs()
            if raw_data:
                products = parse_products(raw_data)
                all_products.extend(products)
            
            if not next_page():
                print("No more pages to process.")
                break
            page_num += 1
        

        
        go_to_first_page()
        scrolldown()

        raw_data = read_logs()
        if raw_data:
            products = parse_products(raw_data)
            all_products.extend(products)
        
        save_to_excel(all_products)
    finally:
        driver.quit()


if __name__ == "__main__":
    main()