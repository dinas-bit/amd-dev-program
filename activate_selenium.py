#!/usr/bin/env python3
"""
AMD AI Developer Program - Step 2: Activate accounts
Using Selenium (Playwright was crashing)
"""
import os
os.environ['TMPDIR'] = '/root/tmp'

import json
import random
import time
import re
import imaplib
import email
import html as htmlmod
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ============ CONFIG ============
CONFIG_FILE = os.path.join(os.path.dirname(__file__), "config.json")

if os.path.exists(CONFIG_FILE):
    with open(CONFIG_FILE) as f:
        cfg = json.load(f)
    IMAP_EMAIL = cfg["imap_email"]
    IMAP_PASS = cfg["imap_pass"]
    PASSWORD = cfg["password"]
else:
    IMAP_EMAIL = "dinahermesa@gmail.com"
    IMAP_PASS = "HermesaagentDina"
    PASSWORD = "DinaSuperBrain2026!"

ACTIVATE_URL = "https://www.amd.com/en/registration/activate-account.html"


# ============ STEP 1: GET TOKENS FROM EMAIL ============
def get_activation_tokens(emails):
    """Fetch activation tokens from IMAP."""
    print(f"\n=== Fetching activation tokens ===")
    print(f"IMAP: {IMAP_EMAIL}")
    
    try:
        mail = imaplib.IMAP4_SSL('imap.gmail.com')
        mail.login(IMAP_EMAIL, IMAP_PASS)
        mail.select('INBOX')
    except Exception as e:
        print(f"❌ IMAP Error: {e}")
        return {}

    tokens = {}

    for email_addr in emails:
        try:
            # Search for activation emails
            status, messages = mail.search(None, 'TO', f'"{email_addr}"')
            msg_ids = messages[0].split()

            if not msg_ids:
                print(f"  {email_addr}: no emails found")
                continue

            # Get the latest email
            status, data = mail.fetch(msg_ids[-1], '(RFC822)')
            msg = email.message_from_bytes(data[0][1])

            body = ''
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == 'text/html':
                        body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                        break
                    elif part.get_content_type() == 'text/plain' and not body:
                        body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
            else:
                body = msg.get_payload(decode=True).decode('utf-8', errors='ignore')

            # Extract token
            clean = re.sub(r'<[^>]+>', '|||', body)
            clean = htmlmod.unescape(clean)
            
            # Try different token patterns
            patterns = [
                r'Token is:\s*\|*\s*([A-Za-z0-9_\-]{5,30})',
                r'token[:\s]+([A-Za-z0-9_\-]{5,30})',
                r'activate[^<]*?([A-Za-z0-9_\-]{20})',
                r'href="[^"]*activate[^"]*?token=([A-Za-z0-9_\-]+)"',
            ]
            
            for pattern in patterns:
                m = re.search(pattern, clean, re.IGNORECASE)
                if m:
                    tokens[email_addr] = m.group(1)
                    print(f"  ✅ {email_addr}: {m.group(1)}")
                    break
            else:
                print(f"  ❌ {email_addr}: token not found in email")
                
        except Exception as e:
            print(f"  ❌ {email_addr}: Error - {str(e)[:50]}")

    mail.logout()
    return tokens


def create_driver():
    """Create a Chrome driver with stealth settings."""
    options = Options()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--headless=new')
    options.add_argument('--disable-gpu')
    options.add_argument('--user-data-dir=/root/tmp/chrome-activate-' + str(random.randint(1000, 9999)))
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument(f'--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{random.randint(124,127)}.0.0.0 Safari/537.36')
    options.binary_location = '/usr/bin/google-chrome'
    
    driver = webdriver.Chrome(options=options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    driver.execute_script("window.chrome = {runtime: {}}")
    return driver


def dismiss_overlays(driver):
    """Dismiss cookie and other overlays."""
    try:
        cookie_btn = driver.find_element(By.ID, 'onetrust-accept-btn-handler')
        driver.execute_script("arguments[0].click();", cookie_btn)
        time.sleep(1)
    except:
        pass
    
    try:
        driver.execute_script("""
            document.querySelectorAll('[class*="overlay"], [class*="modal"], [id*="onetrust"]').forEach(el => {
                el.style.display = 'none';
            });
        """)
    except:
        pass


def activate_account(email_addr, token, idx, total):
    """Activate a single account."""
    print(f"\n[ACT {idx+1}/{total}] {email_addr}")
    print(f"  Token: {token}")
    
    driver = create_driver()
    
    try:
        # Navigate to activation page
        driver.get(ACTIVATE_URL)
        
        # Wait for form
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.ID, 'form-text-30246375'))
        )
        
        # Dismiss overlays
        dismiss_overlays(driver)
        time.sleep(2)
        
        # Fill activation form
        token_field = driver.find_element(By.ID, 'form-text-30246375')
        token_field.clear()
        token_field.send_keys(token)
        
        pass_field = driver.find_element(By.ID, 'form-text-766004985')
        pass_field.clear()
        pass_field.send_keys(PASSWORD)
        
        pass_confirm = driver.find_element(By.ID, 'form-text-766004985_confirm')
        pass_confirm.clear()
        pass_confirm.send_keys(PASSWORD)
        
        time.sleep(1)
        
        # Submit using JavaScript
        driver.execute_script("""
            const btns = document.querySelectorAll('.cmp-form-button');
            for (const btn of btns) {
                if (btn.textContent.trim()) {
                    btn.click();
                    break;
                }
            }
        """)
        
        # Wait for Akamai challenge + resubmit
        success = False
        for attempt in range(8):
            time.sleep(5)
            current_url = driver.current_url
            body_text = driver.find_element(By.TAG_NAME, 'body').text
            
            if 'developer.amd.com' in current_url or 'success' in body_text.lower() or 'activated' in body_text.lower() or 'congratulations' in body_text.lower():
                success = True
                break
            
            # Check if form reappeared (Akamai challenge)
            if 'Access Token' in body_text and len(body_text) > 500:
                print(f"  🔄 Akamai challenge - resubmitting (attempt {attempt+1})")
                
                # Dismiss any new overlays
                dismiss_overlays(driver)
                
                # Re-fill form
                token_field = driver.find_element(By.ID, 'form-text-30246375')
                token_field.clear()
                token_field.send_keys(token)
                
                pass_field = driver.find_element(By.ID, 'form-text-766004985')
                pass_field.clear()
                pass_field.send_keys(PASSWORD)
                
                pass_confirm = driver.find_element(By.ID, 'form-text-766004985_confirm')
                pass_confirm.clear()
                pass_confirm.send_keys(PASSWORD)
                
                time.sleep(1)
                
                # Submit again
                driver.execute_script("""
                    const btns = document.querySelectorAll('.cmp-form-button');
                    for (const btn of btns) {
                        if (btn.textContent.trim()) {
                            btn.click();
                            break;
                        }
                    }
                """)
                time.sleep(15)
                
                if 'developer.amd.com' in driver.current_url:
                    success = True
                break
        
        if success:
            print(f"  ✅ Activated")
            return {"email": email_addr, "status": "activated"}
        else:
            print(f"  ❌ Failed (URL: {driver.current_url})")
            return {"email": email_addr, "status": "failed"}
    
    except Exception as e:
        print(f"  ❌ Error: {str(e)[:100]}")
        return {"email": email_addr, "status": "error"}
    finally:
        driver.quit()


def main():
    import argparse
    parser = argparse.ArgumentParser(description='AMD AI Dev Program - Activate')
    parser.add_argument('--input', type=str, help='Input JSON file from register.py')
    parser.add_argument('--email', type=str, help='Comma-separated emails to activate')
    parser.add_argument('--wait', type=int, default=0, help='Wait seconds before fetching tokens')
    args = parser.parse_args()

    # Get list of emails
    emails = []
    if args.input:
        with open(args.input) as f:
            data = json.load(f)
        emails = [r['email'] for r in data if r['status'] == 'registered']
    elif args.email:
        emails = [e.strip() for e in args.email.split(',')]
    else:
        print("❌ Provide --input or --email")
        return

    if not emails:
        print("❌ No registered emails found")
        return

    print(f"=== AMD Auto Activate — {len(emails)} accounts ===")
    
    # Wait if requested
    if args.wait > 0:
        print(f"Waiting {args.wait} seconds for activation emails...")
        time.sleep(args.wait)

    # Get tokens
    tokens = get_activation_tokens(emails)
    
    if not tokens:
        print("\n❌ No activation tokens found!")
        print("Wait a few minutes and try again.")
        return

    # Activate accounts
    results = []
    for idx, (email_addr, token) in enumerate(tokens.items()):
        result = activate_account(email_addr, token, idx, len(tokens))
        results.append(result)
        time.sleep(random.uniform(3, 7))

    # Save results
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f"amd_activated_{timestamp}.json"
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

    activated = [r for r in results if r['status'] == 'activated']
    print(f"\n{'='*50}")
    print(f"Activated: {len(activated)}/{len(tokens)}")
    print(f"Saved to: {output_file}")
    print(f"{'='*50}")


if __name__ == "__main__":
    main()
