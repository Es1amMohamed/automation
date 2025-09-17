import json, time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium_stealth import stealth
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

COOKIES_FILE = "cookies_tiktok.json"
URL = "https://www.tiktok.com/"

def sanitize_cookie(raw):

    allowed = {"name", "value", "path", "domain", "secure", "expiry", "httpOnly"}
    cookie = {}
    for k, v in raw.items():
        if k not in allowed:
            continue
        if k == "expiry":
            try:
                cookie["expiry"] = int(v)
            except Exception:
                continue
        else:
            cookie[k] = v
    return cookie

def main():
    service = Service(ChromeDriverManager().install())
    options = webdriver.ChromeOptions()
    driver = webdriver.Chrome(service=service, options=options)

    stealth(driver,
        languages=["en-US", "en"],
        vendor="Google Inc.",
        platform="Win32",
        webgl_vendor="Intel Inc.",
        renderer="Intel Iris OpenGL Engine",
        fix_hairline=True,
    )

    try:

        driver.get(URL)
        time.sleep(3)

        with open(COOKIES_FILE, "r", encoding="utf-8") as f:
            raw_cookies = json.load(f)

        added = 0
        for rc in raw_cookies:
            c = sanitize_cookie(rc)
            if "name" not in c or "value" not in c:
                continue
            try:
                driver.add_cookie(c)
                added += 1
            except Exception as e:
                print(f"⚠️ Could not add cookie {c.get('name')} -> {e}")

        print(f"Added {added}/{len(raw_cookies)} cookies. Refreshing...")
        driver.refresh()
        wait = WebDriverWait(driver, 20)

        try:
            upload_btn = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "a[data-e2e='nav-upload'] button"))
            )
            upload_btn.click()
            print("Clicked on Upload button")
        except Exception as e:
            print("Couldn't find Upload button:", e)
            
        time.sleep(5)

        print("Page title:", driver.title)
        print("If you're still not logged in, try opening the site manually in this browser and check cookies/session.")

        time.sleep(15)

    finally:
        driver.quit()
        print("Driver closed")

if __name__ == "__main__":
    main()
