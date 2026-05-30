# AMD AI Developer Program — Registration & Activation Toolkit

Automated tools for registering and activating accounts on the [AMD AI Developer Program](https://www.amd.com/en/registration/ai-dev-program-sign-up-form.html) to claim free ROCm GPU credits for AI/ML workloads.

## Pipeline

```
1. Register  →  2. Activate  →  3. Verify OTC  →  4. Credit Form  →  5. GPU Credits
```

| Step | Script | Status |
|------|--------|--------|
| 1. Register | `register.py` (CloakBrowser) | ✅ Working |
| 1. Register | `register_selenium.py` (Selenium) | ✅ Working |
| 2. Activate | `activate.py` (CloakBrowser) | ⚠️ Akamai blocks POST |
| 3. Verify OTC | `verifyotc.py` | ⏳ Pending activation |
| 4. Credit Form | `credit_form.py` | ⏳ Pending activation |

## Quick Start

### Prerequisites

```bash
pip install cloakbrowser selenium webdriver-manager
```

### Register Account

```bash
# Single account with CloakBrowser (recommended)
python register.py --count 1

# Single account with Selenium
python register_selenium.py --count 1

# With custom config
python register.py --count 1 --config config.json
```

### Activate Account

```bash
# Activate with token from email
python activate.py --token YOUR_TOKEN_HERE
```

### Config

Edit `config.json`:
```json
{
  "domain": "yourdomain.com",
  "imap_server": "imap.gmail.com",
  "imap_user": "your@gmail.com",
  "imap_pass": "your-app-password",
  "password": "YourAMDPassword123!"
}
```

## Account Structure

- **CloakBrowser**: Uses real browser fingerprinting (anti-detection)
- **Selenium**: Standard Chrome automation (more stable, less stealth)
- **IMAP Integration**: Auto-fetches activation tokens from email

## Known Issues

### Akamai Challenge
AMD uses Akamai Bot Manager which blocks automated form submissions on the activation page. The registration form works fine, but the activation POST request gets intercepted.

**Workarounds:**
1. Use a residential proxy (not Tor — AMD blocks Tor exit nodes)
2. Manually activate in a real browser
3. Use CloakBrowser with proper fingerprinting

### Tor Blocked
AMD completely blocks Tor exit nodes (HTTP 403). Do not use Tor for AMD automation.

## Scripts

| Script | Description |
|--------|-------------|
| `register.py` | CloakBrowser-based mass registration |
| `register_selenium.py` | Selenium-based mass registration |
| `register_specific.py` | Register specific accounts |
| `activate.py` | CloakBrowser-based activation |
| `activate_selenium.py` | Selenium-based activation |
| `verifyotc.py` | OTC email verification |
| `credit_form.py` | Submit Marketo form 1908 for GPU credits |
| `fingerprints.py` | Browser fingerprint randomization |
| `config.json` | Configuration file |

## Legal

This tool is for educational purposes. Use at your own risk. The author is not responsible for any misuse.

## License

MIT