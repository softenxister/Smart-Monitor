
import serial
import time
import os

ESP32_PORT = os.getenv("ESP32_PORT", "COM3")
BAUD_RATE = 115200

print("Connecting to ESP32...")

esp32 = serial.Serial(
    ESP32_PORT,
    BAUD_RATE,
    timeout=2
)

time.sleep(2)

print("Connected successfully!")
print("Receiving sensor data...\n")

try:
    while True:
        line = esp32.readline().decode(
            "utf-8", errors="replace"
        ).strip()

        if line:
            print(line)

except KeyboardInterrupt:
    print("\nStopped.")

finally:
    esp32.close()
