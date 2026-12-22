
import serial
import requests
import time
from config import env

# ESP32 configuration
ESP32_PORT = env("ESP32_PORT", "COM3")
BAUD_RATE = 115200

# ThingSpeak configuration
WRITE_API_KEY = env("THINGSPEAK_WRITE_API_KEY")

THINGSPEAK_URL = "https://api.thingspeak.com/update.json"

if not WRITE_API_KEY:
    raise SystemExit("Set THINGSPEAK_WRITE_API_KEY before starting cloud upload.")

print("Connecting to ESP32...")

esp32 = serial.Serial(
    ESP32_PORT,
    BAUD_RATE,
    timeout=2
)

time.sleep(2)

print("ESP32 connected!")
print("Starting ThingSpeak cloud upload...\n")

last_upload = 0
UPLOAD_INTERVAL = 16

try:
    while True:

        line = esp32.readline().decode(
            "utf-8", errors="ignore"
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

        print(
            f"Temperature: {temperature} C | "
            f"Humidity: {humidity}% | "
            f"Light: {light}"
        )

        # ThingSpeak free channels need at least
        # 15 seconds between updates.
        if time.time() - last_upload >= UPLOAD_INTERVAL:

            payload = {
                "api_key": WRITE_API_KEY,
                "field1": temperature,
                "field2": humidity,
                "field3": light,
                "field4": sound,
                "field5": flame,
                "field6": vibration
            }

            try:
                response = requests.post(
                    THINGSPEAK_URL,
                    data=payload,
                    timeout=10
                )

                result = response.json()

                if result.get("entry_id", 0) != 0:
                    print(
                        "Cloud upload successful!",
                        "Entry ID:", result["entry_id"]
                    )
                else:
                    print("Cloud upload failed:", result)

            except requests.RequestException as error:
                print("Connection error:", error)

            last_upload = time.time()

except KeyboardInterrupt:
    print("\nCloud upload stopped.")

finally:
    esp32.close()
    print("ESP32 connection closed.")
