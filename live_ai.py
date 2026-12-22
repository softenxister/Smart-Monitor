
import serial
import time
import joblib
import pandas as pd
import requests
from config import env

# ==================================
# ESP32 CONFIGURATION
# ==================================

ESP32_PORT = env("ESP32_PORT", "COM3")
BAUD_RATE = 115200

# ==================================
# THINGSPEAK CONFIGURATION
# ==================================

WRITE_API_KEY = env("THINGSPEAK_WRITE_API_KEY")

THINGSPEAK_URL = "https://api.thingspeak.com/update.json"

UPLOAD_INTERVAL = 16

# ==================================
# DISCORD CONFIGURATION
# ==================================

DISCORD_WEBHOOK_URL = env("DISCORD_WEBHOOK_URL")

ALERT_COOLDOWN = 300
REQUIRED_CONSECUTIVE = 3

# ==================================
# LOAD AI MODEL
# ==================================

saved_data = joblib.load("environment_model.pkl")

model = saved_data["model"]
features = saved_data["features"]

print("AI model loaded successfully!")
if not WRITE_API_KEY:
    print("ThingSpeak upload disabled: set THINGSPEAK_WRITE_API_KEY to enable it.")

# ==================================
# CONNECT ESP32
# ==================================

esp32 = serial.Serial(
    ESP32_PORT,
    BAUD_RATE,
    timeout=3
)

time.sleep(2)

print("ESP32 connected!")
print("AI monitoring started!\n")

# ==================================
# SYSTEM VARIABLES
# ==================================

last_upload = 0
last_alert = 0

previous_prediction = None
consecutive_count = 0

# ==================================
# DISCORD FUNCTION
# ==================================

def send_discord_alert(prediction, temperature, light, confidence):

    if not DISCORD_WEBHOOK_URL:
        print("Discord alert skipped: set DISCORD_WEBHOOK_URL to enable it.")
        return

    if prediction == "High_Temperature":
        title = "🌡️ HIGH TEMPERATURE ALERT"
        description = "The AI detected a high-temperature condition."

    elif prediction == "Low_Light":
        title = "🌑 LOW LIGHT ALERT"
        description = "The AI detected a low-light condition."

    else:
        return

    message = {
        "embeds": [
            {
                "title": title,
                "description": description,
                "color": 16753920,
                "fields": [
                    {
                        "name": "Temperature",
                        "value": f"{temperature:.1f} °C",
                        "inline": True
                    },
                    {
                        "name": "Light",
                        "value": str(light),
                        "inline": True
                    },
                    {
                        "name": "AI Confidence",
                        "value": f"{confidence:.1f}%",
                        "inline": True
                    }
                ],
                "footer": {
                    "text": "Smart Environment Monitor"
                }
            }
        ]
    }

    try:
        response = requests.post(
            DISCORD_WEBHOOK_URL,
            json=message,
            timeout=10
        )

        if response.status_code in (200, 204):
            print("Discord alert sent successfully!")

        else:
            print(
                "Discord error:",
                response.status_code,
                response.text
            )

    except requests.RequestException as error:
        print("Discord connection error:", error)


# ==================================
# MAIN MONITORING LOOP
# ==================================

try:

    while True:

        line = esp32.readline().decode(
            "utf-8",
            errors="ignore"
        ).strip()

        values = line.split(",")

        if len(values) != 6:
            continue

        try:
            temperature = float(values[0])
            humidity = float(values[1])
            light = int(values[2])
            sound = int(values[3])
            flame = int(values[4])
            vibration = int(values[5])

        except ValueError:
            continue

        if not (-40 <= temperature <= 85):
            continue

        # AI PREDICTION

        input_data = pd.DataFrame(
            [[temperature, light]],
            columns=features
        )

        prediction = model.predict(input_data)[0]

        probabilities = model.predict_proba(input_data)[0]

        confidence = max(probabilities) * 100

        print("----------------------------------")
        print(f"Temperature: {temperature:.1f} C")
        print(f"Humidity: {humidity:.1f}%")
        print(f"Light: {light}")
        print(f"AI Prediction: {prediction}")
        print(f"Confidence: {confidence:.1f}%")

        # ==================================
        # THINGSPEAK UPLOAD
        # ==================================

        if WRITE_API_KEY and time.time() - last_upload >= UPLOAD_INTERVAL:

            prediction_codes = {
                "Normal": 1,
                "Low_Light": 2,
                "High_Temperature": 3
            }

            payload = {
                "api_key": WRITE_API_KEY,
                "field1": temperature,
                "field2": humidity,
                "field3": light,
                "field4": sound,
                "field5": flame,
                "field6": vibration,
                "field7": prediction_codes[prediction],
                "field8": round(confidence, 2)
            }

            try:

                response = requests.post(
                    THINGSPEAK_URL,
                    data=payload,
                    timeout=10
                )

                result = response.json()

                if result.get("entry_id", 0) != 0:
                    print("ThingSpeak upload successful!")

                else:
                    print("ThingSpeak upload failed:", result)

            except requests.RequestException as error:
                print("ThingSpeak error:", error)

            last_upload = time.time()

        # ==================================
        # CONSECUTIVE PREDICTION CHECK
        # ==================================

        if prediction == previous_prediction:
            consecutive_count += 1

        else:
            previous_prediction = prediction
            consecutive_count = 1

        # ==================================
        # DISCORD ALERT CHECK
        # ==================================

        if (
            prediction in ["High_Temperature", "Low_Light"]
            and consecutive_count >= REQUIRED_CONSECUTIVE
            and time.time() - last_alert >= ALERT_COOLDOWN
        ):

            send_discord_alert(
                prediction,
                temperature,
                light,
                confidence
            )

            last_alert = time.time()

except KeyboardInterrupt:

    print("\nStopping monitoring...")

finally:

    esp32.close()

    print("ESP32 disconnected.")
