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
                "https://jobflash.github.io/main"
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
    
@app.route("/automate", methods=["POST"])
def automate():

    options = Options()
    options.binary_location = "/usr/bin/chromium"
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=options)

    try:
        # 1. Open external website
        driver.get("https://google.com")

        wait = WebDriverWait(driver, 20)

        # 2. Find the input field
        input_box = wait.until(
            EC.presence_of_element_located(
                (By.ID, "search")
            )
        )

        # 3. Enter your predefined text
        input_box.send_keys("Your existing text")

        # 4. Click the required button
        driver.find_element(
            By.ID, "submit"
        ).click()

        # 5. Wait for the result
        result_element = wait.until(
            EC.visibility_of_element_located(
                (By.CLASS_NAME, "result")
            )
        )

        # 6. Extract the text
        extracted_text = result_element.text

        return jsonify({
            "result": extracted_text
        })

    except Exception:
        app.logger.exception("Automation failed")
        return jsonify({
            "error": "Unable to retrieve the information."
        }), 500

    finally:
        driver.quit()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
