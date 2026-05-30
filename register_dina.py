#!/usr/bin/env python3
"""
AMD AI Developer Program - Register with dinahermesa@gmail.com
"""
import os
os.environ['TMPDIR'] = '/root/tmp'

import json
import random
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

REGISTER_URL = "https://www.amd.com/en/registration/ai-dev-program-sign-up-form.html"
CUSTTARG = "aHR0cHM6Ly9kZXZlbG9wZXIuYW1kLmNvbT9SZWxheVN0YXRlPQ=="

# Register multiple accounts with same email (different personas)
ACCOUNTS = [
    {
        "email": "dinahermesa@gmail.com",
        "first": "Salfian",
        "last": "World",
        "company": "NUS Singapore",
        "country": "Indonesia",
        "github": "aanbisaa-sit",
        "label": "account-1-indonesia"
    },
    {
        "email": "dinahermesa@gmail.com",
        "first": "Messy",
        "last": "Diji",
        "company": "National University of Singapore",
        "country": "Singapore",
        "github": "messydiji-hub",
        "label": "account-2-singapore"
    }
]

PASSWORD = "DinaSuperBrain2026!"


def create_driver():
    options = Options()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--headless=new')
    options.add_argument('--disable-gpu')
    options.add_argument('--user-data-dir=/root/tmp/chrome-amd-' + str(random.randint(1000, 9999)))
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument(f'--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{random.randint(124,127)}.0.0.0 Safari/537.36')
    options.binary_location = '/usr/bin/google-chrome'
    
    driver = webdriver.Chrome(options=options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    driver.execute_script("window.chrome = {runtime: {}}")
    return driver


def dismiss_overlays(driver):
    try:
        cookie_btn = driver.find_element(By.ID, 'onetrust-accept-btn-handler')
        driver.execute_script("arguments[0].click();", cookie_btn)
        time.sleep(1)
    except:
        pass
    try:
        driver.execute_script("document.querySelectorAll('[class*=\"overlay\"], [class*=\"modal\"], [id*=\"onetrust\"]').forEach(el => el.style.display = 'none');")
    except:
        pass


def fill_form(driver, account):
    driver.find_element(By.ID, 'form-text-1444782869').send_keys(account['first'])
    driver.find_element(By.ID, 'form-text-1891447162').send_keys(account['last'])
    driver.find_element(By.ID, 'form-text-1830320319').send_keys(account['email'])
    driver.find_element(By.ID, 'form-text-417351009').send_keys(account['company'])
    
    Select(driver.find_element(By.ID, 'country-dropdown-1299606956')).select_by_visible_text(account['country'])
    
    try:
        Select(driver.find_element(By.ID, 'language-dropdown-765462299')).select_by_visible_text('English')
    except:
        pass
    
    for cb in driver.find_elements(By.CSS_SELECTOR, '#new_form input[type="checkbox"]'):
        if not cb.is_selected():
            driver.execute_script("arguments[0].click();", cb)


def check_success(driver):
    body_text = driver.find_element(By.TAG_NAME, 'body').text.lower()
    url = driver.current_url.lower()
    
    if 'activate' in url:
        return True
    if 'thank you' in body_text or 'successfully' in body_text:
        return True
    if 'check your email' in body_text:
        return True
    if 'confirmation' in body_text and 'email' in body_text:
        return True
    
    return False


def register_account(account, idx, total):
    print(f"\n[REG {idx+1}/{total}] {account['first']} {account['last']} ({account['label']})")
    print(f"  Email: {account['email']}")
    print(f"  Country: {account['country']}")
    
    driver = create_driver()
    
    try:
        url = f"{REGISTER_URL}?custtarg={CUSTTARG}"
        driver.get(url)
        
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.ID, 'form-text-1444782869'))
        )
        
        dismiss_overlays(driver)
        time.sleep(2)
        
        fill_form(driver, account)
        time.sleep(1)
        
        driver.execute_script("document.getElementById('form-button-1857186030').click();")
        
        success = False
        for attempt in range(10):
            time.sleep(8)
            
            if check_success(driver):
                success = True
                break
            
            try:
                body_text = driver.find_element(By.TAG_NAME, 'body').text
                if 'First Name' in body_text and len(body_text) > 500:
                    print(f"  🔄 Akamai challenge - resubmitting (attempt {attempt+1})")
                    dismiss_overlays(driver)
                    time.sleep(2)
                    
                    # Clear and re-fill
                    for field_id in ['form-text-1444782869', 'form-text-1891447162', 'form-text-1830320319', 'form-text-417351009']:
                        driver.find_element(By.ID, field_id).clear()
                    
                    fill_form(driver, account)
                    time.sleep(1)
                    driver.execute_script("document.getElementById('form-button-1857186030').click();")
                    time.sleep(10)
                    
                    if check_success(driver):
                        success = True
                    break
            except:
                pass
        
        if not success:
            success = check_success(driver)
        
        if success:
            print(f"  ✅ Registered!")
            driver.save_screenshot(f"/opt/amd-register/screenshot_{account['label']}.png")
            return {"email": account['email'], "label": account['label'], "github": account['github'], "status": "registered"}
        else:
            print(f"  ❌ Failed")
            driver.save_screenshot(f"/opt/amd-register/screenshot_{account['label']}_failed.png")
            body_text = driver.find_element(By.TAG_NAME, 'body').text[:300]
            print(f"  Page: {body_text}")
            return {"email": account['email'], "label": account['label'], "github": account['github'], "status": "failed"}
    
    except Exception as e:
        print(f"  ❌ Error: {str(e)[:100]}")
        return {"email": account['email'], "label": account['label'], "github": account['github'], "status": "error"}
    finally:
        driver.quit()


def main():
    print(f"=== AMD Register — {len(ACCOUNTS)} accounts with dinahermesa@gmail.com ===\n")

    results = []
    for idx, account in enumerate(ACCOUNTS):
        result = register_account(account, idx, len(ACCOUNTS))
        results.append(result)
        time.sleep(random.uniform(5, 10))

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f"amd_registered_dina_{timestamp}.json"
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

    registered = [r for r in results if r['status'] == 'registered']
    print(f"\n{'='*50}")
    print(f"Registered: {len(registered)}/{len(ACCOUNTS)}")
    print(f"Saved to: {output_file}")
    print(f"{'='*50}")
    
    if registered:
        print(f"\nNext: auto-activate via IMAP (dinahermesa@gmail.com)")
        print(f"Run: python3 activate_dina.py --input {output_file}")


if __name__ == "__main__":
    main()
