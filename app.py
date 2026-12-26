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

    driver = None

    try:
        driver = webdriver.Chrome(options=options)

        # Open Bing
        driver.get("https://www.bing.com")

        wait = WebDriverWait(driver, 25)

        # Locate Bing search input
        search_box = wait.until(
            EC.element_to_be_clickable(
                (By.ID, "uaseabox")
            )
        )

        # Enter predefined text
        search_box.send_keys("What is forex trading?")

        # Submit search
        search_box.submit()

        # Wait for search results
        results = wait.until(
            EC.presence_of_element_located(
                (By.ID, "b_results")
            )
        )

        # Extract result text
        extracted_text = results.text

        return jsonify({
            "status": "success",
            "result": extracted_text
        })

    except Exception as e:

        app.logger.exception("Bing automation failed")

        return jsonify({
            "status": "failed",
            "error": str(e)
        }), 500

    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
