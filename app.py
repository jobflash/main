from flask import Flask, jsonify
from flask_cors import CORS
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

app = Flask(__name__)

CORS(
    app,
    resources={
        r"/*": {
            "origins": [
                "https://jobflash.github.io"
            ],
            "methods": ["GET", "POST", "OPTIONS"],
            "allow_headers": ["Content-Type"]
        }
    }
)

@app.route("/")
def home():
    return {
        "status": "success",
        "message": "Your automation backend is running!"
    }
    
from selenium.webdriver.common.keys import Keys


@app.route("/automate", methods=["POST"])
def automate():

    options = Options()
    options.binary_location = "/usr/bin/chromium"
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1365,900")
    options.add_argument("--enable-logging")

    driver = None
    stage = "Starting Chrome"

    try:
        driver = webdriver.Chrome(options=options)

        stage = "Opening Bing"
        driver.get("https://www.bing.com")

        stage = "Checking page title"
        title = driver.title

        stage = "Finding search input"
        wait = WebDriverWait(driver, 25)

        search_box = wait.until(
            EC.visibility_of_element_located(
                (By.ID, "uaseabox")
            )
        )

        stage = "Entering search text"
        search_box.send_keys("What is forex trading?")

        stage = "Submitting search"
        search_box.submit()

        stage = "Waiting for results"

        results = wait.until(
            EC.presence_of_element_located(
                (By.ID, "b_results")
            )
        )

        stage = "Extracting text"
        extracted_text = results.text

        return jsonify({
            "status": "success",
            "result": extracted_text,
            "page_title": title
        })

    except Exception as e:

        app.logger.exception(
            "Automation failed at: %s", stage
        )

        return jsonify({
            "status": "failed",
            "failed_at": stage,
            "error_type": type(e).__name__,
            "error": str(e),
            "browser_title": (
                driver.title if driver else None
            ),
            "current_url": (
                driver.current_url if driver else None
            )
        }), 500

    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
