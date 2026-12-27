
import os
import logging
from threading import Lock

from flask import Flask, jsonify
from flask_cors import CORS

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ----------------------------------
# FLASK CONFIGURATION
# ----------------------------------

app = Flask(__name__)

CORS(
    app,
    resources={
        r"/*": {
            "origins": ["https://jobflash.github.io"],
            "methods": ["GET", "POST", "OPTIONS"],
            "allow_headers": ["Content-Type"]
        }
    }
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Allow only one Selenium session at a time
automation_lock = Lock()


# ----------------------------------
# CHROME CONFIGURATION
# ----------------------------------

def create_driver():

    chrome_options = Options()

    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-background-networking")
    chrome_options.add_argument("--disable-sync")
    chrome_options.add_argument("--no-zygote")
    chrome_options.add_argument("--renderer-process-limit=1")
    chrome_options.add_argument("--window-size=1280,720")

    # Use the system-installed Chromium and driver
    chrome_options.binary_location = "/usr/bin/chromium"

    return webdriver.Chrome(options=chrome_options)


# ----------------------------------
# HOME ROUTE
# ----------------------------------

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "status": "success",
        "message": "Automation backend is running."
    })


# ----------------------------------
# TEST ROUTE
# ----------------------------------

@app.route("/test", methods=["GET", "POST"])
def test():

    return jsonify({
        "status": "success",
        "message": "Backend connection is working!"
    })


# ----------------------------------
# AUTOMATION ROUTE
# ----------------------------------

@app.route("/automate", methods=["POST"])
def automate():

    # Prevent multiple Chrome instances running together
    if not automation_lock.acquire(blocking=False):

        return jsonify({
            "status": "busy",
            "message": "Another automation is running. Please try again shortly."
        }), 429

    driver = None
    current_stage = "Starting automation"

    try:

        # Start Chrome
        current_stage = "Starting Chrome"

        logger.info("Starting Chrome browser")

        driver = create_driver()

        wait = WebDriverWait(driver, 25)

        # Open Bing
        current_stage = "Opening Bing"

        logger.info("Opening Bing")

        driver.get("https://www.bing.com")

        # Find search input
        current_stage = "Finding search input"

        logger.info("Looking for search input")

        search_box = wait.until(
            EC.element_to_be_clickable(
                (By.NAME, "q")
            )
        )

        # Enter search text
        current_stage = "Entering search text"

        search_box.clear()
        search_box.send_keys("What is forex trading?")
        search_box.submit()

        # Wait for search results
        current_stage = "Waiting for search results"

        wait.until(
            EC.presence_of_element_located(
                (By.ID, "b_results")
            )
        )

        # Extract search results
        current_stage = "Waiting for search results"
        
        # Allow the search page to load
        wait.until(
            lambda d: d.execute_script(
                "return document.readyState"
            ) == "complete"
        )
        
        current_stage = "Extracting search results"
        
        results = ""
        
        # Try several possible result containers
        selectors = [
            "#b_results",
            "#b_results .b_algo",
            "main",
            "body"
        ]
        
        for selector in selectors:
        
            try:
                elements = driver.find_elements(
                    By.CSS_SELECTOR, selector
                )
        
                collected = []
        
                for element in elements:
                    text = element.text.strip()
        
                    if text and text not in collected:
                        collected.append(text)
        
                results = "\n\n".join(collected)
                logger.info("Extracted text length: %s", len(results))
                logger.info("Extracted results: %s", results[:1000])

                if len(results) > 100:
                    break
        
            except Exception as e:
                logger.warning(
                    "Selector %s failed: %s", selector, e
                )
        
        # Check whether Bing returned a verification page
        if not results.strip() or len(results) < 50:
        
            page_title = driver.title
            page_url = driver.current_url
        
            raise Exception(
                f"No useful search results found. "
                f"Page title: {page_title}. "
                f"URL: {page_url}. "
                f"Page text: {driver.find_element(By.TAG_NAME, 'body').text[:1500]}"
            )
        logger.info("Automation completed successfully")

        return jsonify({
            "status": "success",
            "message": "Automation completed successfully.",
            "results": results
        })

    except Exception as e:

        logger.exception("Automation failed")

        return jsonify({
            "status": "error",
            "failed_at": current_stage,
            "error_type": type(e).__name__,
            "error": str(e)
        }), 500

    finally:

        # Always close Chrome to release memory
        if driver is not None:

            try:
                driver.quit()
                logger.info("Chrome browser closed successfully")

            except Exception:
                logger.exception("Error closing Chrome")

        automation_lock.release()


# ----------------------------------
# START SERVER
# ----------------------------------

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 10000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
