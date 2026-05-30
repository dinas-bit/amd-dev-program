#!/usr/bin/env python3
"""
AMD AI Developer Program - Step 1: Register accounts
Using Selenium (Playwright was crashing)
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
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException

# ============ CONFIG ============
CONFIG_FILE = os.path.join(os.path.dirname(__file__), "config.json")

if os.path.exists(CONFIG_FILE):
    with open(CONFIG_FILE) as f:
        cfg = json.load(f)
    DOMAIN = cfg["domain"]
else:
    DOMAIN = "dinahermesa.com"

REGISTER_URL = "https://www.amd.com/en/registration/ai-dev-program-sign-up-form.html"
CUSTTARG = "aHR0cHM6Ly9kZXZlbG9wZXIuYW1kLmNvbT9SZWxheVN0YXRlPQ=="

# ============ PEOPLE GENERATOR ============
def generate_people(count):
    """Generate realistic people."""
    first_names = [
        "James", "Emma", "Hiroshi", "Priya", "Lars", "Chen", "Marco", "Sarah", "Ahmed", "Julia",
        "Kenji", "Ana", "Viktor", "Lisa", "Ravi", "Olga", "David", "Fatima", "Michael", "Yuki",
        "Roberto", "Nina", "Ali", "Sophie", "Tom", "Ingrid", "Pablo", "Mika", "Hassan", "Rachel",
        "Alexander", "Maria", "Dmitri", "Aisha", "Henrik", "Mei", "Carlos", "Anna", "Omar", "Erik",
        "Lena", "Nathan", "Isabella", "Daniel", "Lucas", "Sophia", "Andrei", "Yuna", "Felix", "Nadia",
        "Oscar", "Hana", "Stefan", "Leila", "Mateo", "Chloe", "Ivan", "Amara", "Leo", "Zara",
        "Nikolai", "Sakura", "Gabriel", "Ines", "Arjun", "Elise", "Tariq", "Freya", "Sven", "Mina",
        "Hugo", "Daria", "Kai", "Lucia", "Oleg", "Noor", "Finn", "Yara", "Anton", "Ava",
        "Maxim", "Isla", "Romain", "Ananya", "Tobias", "Camila", "Jens", "Layla", "Ruben", "Emilia",
        "Akira", "Petra", "Samir", "Vera", "Liam", "Rina", "Emir", "Clara", "Theo", "Mira",
    ]
    last_names = [
        "Wilson", "Thompson", "Yamamoto", "Sharma", "Eriksson", "Wei", "Bianchi", "Brien", "Mansour", "Schneider",
        "Nakamura", "Garcia", "Petrov", "Berg", "Kumar", "Novak", "Park", "Zahra", "Brown", "Sato",
        "Ferreira", "Johansson", "Reza", "Dubois", "Mitchell", "Larsen", "Rodriguez", "Virtanen", "Ali", "Green",
        "Kowalski", "Hansen", "Kim", "Brooks", "Rossi", "Hassan", "Zhang", "Silva", "Nguyen", "Hoffmann",
        "Mendez", "Khan", "Anderson", "Martin", "Patel", "Chen", "Muller", "Tanaka", "Santos", "Ivanov",
        "Okafor", "Lindqvist", "Moreau", "Takahashi", "Gupta", "Volkov", "Fernandez", "Watanabe", "Singh", "Fischer",
        "Costa", "Yamada", "Popov", "Suzuki", "Morozov", "Almeida", "Ito", "Sokolov", "Oliveira", "Kato",
        "Kozlov", "Pereira", "Mori", "Novikov", "Ribeiro", "Hayashi", "Fedorov", "Carvalho", "Ogawa", "Barros",
        "Kimura", "Sorokin", "Martins", "Shimizu", "Kuznetsov", "Gomes", "Fujita", "Lebedev", "Lopes", "Endo",
        "Smirnov", "Dias", "Ishida", "Orlov", "Rocha", "Matsuda", "Pavlov", "Araujo", "Volkov", "Nunes",
    ]
    companies = [
        "Stanford University", "Imperial College London", "University of Tokyo", "IIT Bombay",
        "KTH Royal Institute", "Peking University", "Sapienza University", "Trinity College Dublin",
        "TU Munich", "Kyoto University", "MIT", "Osaka University", "UNICAMP",
        "University of Toronto", "NTNU", "Aalto University", "University of Melbourne", "ETH Zurich",
        "Carnegie Mellon University", "University of Cambridge", "Tsinghua University",
        "NUS Singapore", "KAIST", "University of Sydney", "TU Berlin",
        "University of Edinburgh", "McGill University", "Technion",
        "EPFL", "Georgia Tech", "UC Berkeley", "Caltech",
        "University of Oxford", "Harvard University", "Princeton University",
        "DeepMind Research", "Meta AI", "Microsoft Research", "NVIDIA Research",
        "Hugging Face", "Databricks", "Scale AI", "Mistral AI",
        "Siemens AG", "Samsung Electronics", "Bosch AI", "Philips Research",
    ]
    countries = [
        "United States", "United Kingdom", "Germany", "France", "Japan",
        "India", "Canada", "Australia", "Brazil", "Sweden",
        "Korea, Republic of", "China", "Italy", "Spain", "Netherlands",
        "Switzerland", "Denmark", "Finland", "Norway", "Ireland",
        "Israel", "Singapore", "Pakistan", "Egypt", "Turkey",
        "Argentina", "Saudi Arabia", "Poland",
    ]

    pool = []
    used_combos = set()
    random.shuffle(first_names)
    random.shuffle(last_names)

    for i in range(min(count, len(first_names))):
        first = first_names[i]
        last = last_names[i % len(last_names)]
        combo = f"{first}_{last}"
        if combo in used_combos:
            last = last_names[(i + 50) % len(last_names)]
            combo = f"{first}_{last}"
        used_combos.add(combo)
        pool.append({
            "first": first, "last": last,
            "company": random.choice(companies),
            "country": random.choice(countries)
        })

    random.shuffle(pool)
    return pool[:count]


def create_driver():
    """Create a Chrome driver with stealth settings."""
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
    """Dismiss cookie and other overlays."""
    # OneTrust cookie banner
    try:
        cookie_btn = driver.find_element(By.ID, 'onetrust-accept-btn-handler')
        driver.execute_script("arguments[0].click();", cookie_btn)
        time.sleep(1)
    except:
        pass
    
    # Try to hide any fixed/absolute overlays
    try:
        driver.execute_script("""
            document.querySelectorAll('[class*="overlay"], [class*="modal"], [id*="onetrust"]').forEach(el => {
                el.style.display = 'none';
            });
        """)
    except:
        pass


def fill_form(driver, person, email_addr):
    """Fill the registration form."""
    # Clear and fill first name
    first_name = driver.find_element(By.ID, 'form-text-1444782869')
    first_name.clear()
    first_name.send_keys(person['first'])
    
    # Clear and fill last name
    last_name = driver.find_element(By.ID, 'form-text-1891447162')
    last_name.clear()
    last_name.send_keys(person['last'])
    
    # Clear and fill email
    email = driver.find_element(By.ID, 'form-text-1830320319')
    email.clear()
    email.send_keys(email_addr)
    
    # Clear and fill company
    company = driver.find_element(By.ID, 'form-text-417351009')
    company.clear()
    company.send_keys(person['company'])
    
    # Select country
    country_select = Select(driver.find_element(By.ID, 'country-dropdown-1299606956'))
    country_select.select_by_visible_text(person['country'])
    
    # Select language
    try:
        lang_select = Select(driver.find_element(By.ID, 'language-dropdown-765462299'))
        lang_select.select_by_visible_text('English')
    except:
        pass
    
    # Check checkboxes
    checkboxes = driver.find_elements(By.CSS_SELECTOR, '#new_form input[type="checkbox"]')
    for cb in checkboxes:
        if not cb.is_selected():
            driver.execute_script("arguments[0].click();", cb)


def register_account(person, idx, total):
    """Register a single account."""
    email_addr = f"{person['first'].lower()}.{person['last'].lower()}{random.randint(10,99)}@{DOMAIN}"
    print(f"\n[REG {idx+1}/{total}] {person['first']} {person['last']} | {email_addr}")
    
    driver = create_driver()
    
    try:
        # Navigate to form
        url = f"{REGISTER_URL}?custtarg={CUSTTARG}"
        driver.get(url)
        
        # Wait for form
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.ID, 'form-text-1444782869'))
        )
        
        # Dismiss overlays
        dismiss_overlays(driver)
        time.sleep(2)
        
        # Fill form
        fill_form(driver, person, email_addr)
        time.sleep(1)
        
        # Submit using JavaScript
        driver.execute_script("document.getElementById('form-button-1857186030').click();")
        
        # Wait for Akamai challenge + resubmit
        success = False
        for attempt in range(8):
            time.sleep(5)
            current_url = driver.current_url
            
            if 'activate' in current_url.lower():
                success = True
                break
            
            # Check if form reappeared (Akamai challenge)
            try:
                body_text = driver.find_element(By.TAG_NAME, 'body').text
                if 'First Name' in body_text and len(body_text) > 500:
                    print(f"  🔄 Akamai challenge - resubmitting (attempt {attempt+1})")
                    
                    # Dismiss any new overlays
                    dismiss_overlays(driver)
                    
                    # Re-fill form
                    fill_form(driver, person, email_addr)
                    time.sleep(1)
                    
                    # Submit again
                    driver.execute_script("document.getElementById('form-button-1857186030').click();")
                    time.sleep(15)
                    
                    if 'activate' in driver.current_url.lower():
                        success = True
                    break
            except:
                pass
        
        if success:
            print(f"  ✅ Registered")
            return {"email": email_addr, "person": person, "status": "registered"}
        else:
            print(f"  ❌ Failed (URL: {driver.current_url})")
            return {"email": email_addr, "person": person, "status": "failed"}
    
    except Exception as e:
        print(f"  ❌ Error: {str(e)[:100]}")
        return {"email": email_addr, "person": person, "status": "error"}
    finally:
        driver.quit()


def main():
    import argparse
    parser = argparse.ArgumentParser(description='AMD AI Dev Program - Register')
    parser.add_argument('--count', type=int, default=5, help='Number of accounts to register')
    args = parser.parse_args()

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f"amd_registered_{timestamp}.json"

    people = generate_people(args.count)
    print(f"=== AMD Auto Register — {len(people)} accounts ===")
    print(f"Domain: @{DOMAIN}\n")

    results = []
    for idx, person in enumerate(people):
        result = register_account(person, idx, len(people))
        results.append(result)
        time.sleep(random.uniform(3, 7))

    registered = [r for r in results if r['status'] == 'registered']

    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

    print(f"\n{'='*50}")
    print(f"Registered: {len(registered)}/{len(people)}")
    print(f"Saved to: {output_file}")
    print(f"{'='*50}")


if __name__ == "__main__":
    main()
